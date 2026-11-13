import json

import networkx as nx
import pytest

import src.session as session
from src.adaptive_replanner import AdaptiveReplanner
from src.attack_evolution import run_attack_evolution
from src.defense_model import DefenseOutcome, evaluate_event
from src.network_model import topology_edges
from src.provenance import write_q_metadata
from src.q_learning_agent import QLearningAgent
from src.simulation_environment import SimulationEnvironment
from webui.timeline_graph import build_timeline


SCENARIO = "weak_both"
APP_STATE = (SCENARIO, "application_server", False, 3)


def write_q_table(path, values):
    path.write_text(json.dumps([
        {"state": list(state), "action": action, "value": value}
        for (state, action), value in values.items()
    ]), encoding="utf-8")
    write_q_metadata(path, topology_id="aae_v3_r2")
    return path


def deterministic_defense(blocked_sensors=(), block_once=False):
    blocked_sensors = set(blocked_sensors)

    class ControlledEnvironment(SimulationEnvironment):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self._blocked_once = set()

            def decide(sensor_id=None):
                should_block = sensor_id in blocked_sensors
                if block_once:
                    should_block = should_block and sensor_id not in self._blocked_once
                    if should_block:
                        self._blocked_once.add(sensor_id)
                if should_block:
                    return evaluate_event(DefenseOutcome.BLOCKED, sensor_id)
                return evaluate_event(DefenseOutcome.NOT_DETECTED, sensor_id)

            self.defense.decide = decide

    return ControlledEnvironment


def test_planner_avoids_observed_block_and_only_returns_simple_legal_paths():
    graph = nx.DiGraph([
        ("attacker", "web"), ("web", "mail"), ("web", "auth"),
        ("mail", "web"), ("mail", "database"),
        ("auth", "database"),
    ])
    agent = QLearningAgent(seed=11, scenario_aware=False)
    state = type("State", (), {
        "current_node": "web", "scenario_name": "s", "defense_mode": False,
        "progress_steps": 1,
    })()
    planner = AdaptiveReplanner(agent, graph)

    before = planner.plan(state)
    assert before.route in (("web", "mail", "database"), ("web", "auth", "database"))
    planner.observe_block("web", before.route[1])
    after = planner.plan(state)

    assert after.route[1] != before.route[1]
    assert after.avoidance_active
    assert all(len(route["route"]) == len(set(route["route"]))
               for route in after.candidates)
    assert all(all(graph.has_edge(a, b) for a, b in zip(route["route"], route["route"][1:]))
               for route in after.candidates)


def test_blocked_route_replans_to_alternative_and_records_full_cycle(tmp_path, monkeypatch):
    monkeypatch.setattr(session, "SimulationEnvironment", deterministic_defense({"Sensor B"}))
    q_path = write_q_table(tmp_path / "q.json", {
        (APP_STATE, "file_server"): 9.0,
        (APP_STATE, "database"): 2.0,
        (APP_STATE, "internal_server"): 1.0,
    })

    rows = run_attack_evolution(
        scenario_name=SCENARIO, attempts=1, seed=9, q_table_path=str(q_path),
        output_dir=str(tmp_path / "adaptive"), topology_id="aae_v3_r2",
        adaptive_replanning=True, max_decisions=8,
    )
    events = json.loads((tmp_path / "adaptive" / "events.json").read_text(encoding="utf-8"))
    blocked = next(e for e in events if e.get("event_type") == "defense_responded"
                   and e.get("outcome") == "BLOCKED")
    feedback = next(e for e in events if e.get("event_type") == "feedback_observed"
                    and e.get("decision_id") == blocked["decision_id"])
    update = next(e for e in events if e.get("event_type") == "q_updated"
                  and e.get("decision_id") == blocked["decision_id"])
    replanned = next(e for e in events if e.get("event_type") == "route_replanned"
                     and e.get("decision_id") == blocked["decision_id"])
    next_action = next(e for e in events if e.get("event_type") == "decision_made"
                       and e.get("event_index", 0) > replanned["event_index"])

    assert blocked["current_node_after"] == blocked["from_node"] == "application_server"
    assert blocked["entered_node"] is None
    assert feedback["observed_feedback"] == "BLOCKED"
    assert update["action"] == blocked["requested_node"]
    assert update["q_after"] < update["q_before"]
    assert replanned["selected_route"][0] == "application_server"
    assert replanned["selected_route"][1] == "database"
    assert replanned["route_change_cause"] == "temporary_block_avoidance"
    assert replanned["route_changed"] is True
    assert next_action["from_node"] == "application_server"
    assert next_action["to_node"] == "database"
    assert any(e.get("event_type") == "route_completed" and e.get("reached_database")
               for e in events)
    groups = build_timeline(events, 1)
    phase_types = {phase["event_type"] for group in groups for phase in group["phases"]}
    assert {"feedback_observed", "q_updated", "route_replanned"} <= phase_types
    assert len(rows) > 0


def test_multiple_blocks_replan_again_and_stop_at_decision_limit(tmp_path, monkeypatch):
    monkeypatch.setattr(
        session, "SimulationEnvironment", deterministic_defense({"Sensor B", "Sensor C"}),
    )
    q_path = write_q_table(tmp_path / "q.json", {
        (APP_STATE, "file_server"): 9.0,
        (APP_STATE, "database"): 2.0,
        (APP_STATE, "internal_server"): 1.0,
    })

    run_attack_evolution(
        scenario_name=SCENARIO, attempts=1, seed=3, q_table_path=str(q_path),
        output_dir=str(tmp_path / "adaptive"), topology_id="aae_v3_r2",
        adaptive_replanning=True, max_decisions=10,
    )
    events = json.loads((tmp_path / "adaptive" / "events.json").read_text(encoding="utf-8"))
    blocked_count = sum(e.get("event_type") == "feedback_observed"
                        and e.get("observed_feedback") == "BLOCKED" for e in events)
    replans = [e for e in events if e.get("event_type") == "route_replanned"
               and e.get("replan_trigger") == "defense_feedback"]

    assert blocked_count >= 2
    assert len(replans) >= 2
    assert events[-2]["event_type"] == "attempt_terminated"
    assert events[-2]["terminal_reason"] == "max_decisions"
    assert events[-2]["decision_count"] == 10


def test_only_route_is_retried_after_block_without_inventing_an_edge(tmp_path, monkeypatch):
    controlled = deterministic_defense({"Sensor B"}, block_once=True)

    class NoAlternativeEnvironment(controlled):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.graph.remove_edges_from([
                ("application_server", "database"),
                ("application_server", "internal_server"),
            ])
            self.graph.remove_edges_from([
                ("file_server", node) for node in list(self.graph.successors("file_server"))
                if node != "database"
            ])

    monkeypatch.setattr(session, "SimulationEnvironment", NoAlternativeEnvironment)
    q_path = write_q_table(tmp_path / "q.json", {
        (APP_STATE, "file_server"): 9.0,
        (APP_STATE, "database"): 2.0,
        (APP_STATE, "internal_server"): 1.0,
    })

    run_attack_evolution(
        scenario_name=SCENARIO, attempts=1, seed=6, q_table_path=str(q_path),
        output_dir=str(tmp_path / "adaptive"), topology_id="aae_v3_r2",
        adaptive_replanning=True, max_decisions=8,
    )
    events = json.loads((tmp_path / "adaptive" / "events.json").read_text(encoding="utf-8"))
    blocked = next(e for e in events if e.get("event_type") == "feedback_observed"
                   and e.get("observed_feedback") == "BLOCKED"
                   and e.get("from_node") == "application_server")
    retry_plan = next(e for e in events if e.get("event_type") == "route_replanned"
                      and e.get("decision_id") == blocked["decision_id"])
    actions = [e for e in events if e.get("event_type") == "decision_made"]
    graph_edges = set(topology_edges("aae_v3_r2"))

    assert retry_plan["retry_fallback"] is True
    assert retry_plan["selected_route"][:2] == ["application_server", "file_server"]
    assert all((e["from_node"], e["to_node"]) in graph_edges for e in actions)
    assert any(e.get("event_type") == "route_completed" for e in events)


def test_q_learning_persists_across_attempts_and_changes_next_attempt_choice(tmp_path, monkeypatch):
    monkeypatch.setattr(session, "SimulationEnvironment", deterministic_defense({"Sensor B"}))
    q_path = write_q_table(tmp_path / "q.json", {
        (APP_STATE, "file_server"): 2.5,
        (APP_STATE, "database"): 2.0,
        (APP_STATE, "internal_server"): 1.0,
    })

    run_attack_evolution(
        scenario_name=SCENARIO, attempts=2, seed=12, q_table_path=str(q_path),
        output_dir=str(tmp_path / "adaptive"), topology_id="aae_v3_r2",
        adaptive_replanning=True, max_decisions=8,
    )
    events = json.loads((tmp_path / "adaptive" / "events.json").read_text(encoding="utf-8"))
    attempt1_update = next(e for e in events if e.get("event_type") == "q_updated"
                           and e.get("attempt") == 1 and e.get("state", {}).get("node") == "application_server")
    attempt2_decision = next(e for e in events if e.get("event_type") == "decision_made"
                             and e.get("attempt") == 2 and e.get("from_node") == "application_server")

    assert attempt1_update["q_after"] < attempt1_update["q_before"]
    assert attempt2_decision["q_values_before"]["file_server"] == pytest.approx(
        attempt1_update["q_after"]
    )
    assert attempt2_decision["q_values_before"]["database"] > attempt2_decision["q_values_before"]["file_server"]
    assert attempt2_decision["to_node"] == "database"
    assert attempt2_decision["selection_reason"] == "adaptive_q_route_score"


def test_successful_path_is_not_perturbed_when_no_block_occurs(tmp_path, monkeypatch):
    monkeypatch.setattr(session, "SimulationEnvironment", deterministic_defense())
    q_path = write_q_table(tmp_path / "q.json", {
        ((SCENARIO, "attacker", False, 0), "internet"): 1.0,
        ((SCENARIO, "internet", False, 1), "web_server"): 10.0,
        ((SCENARIO, "internet", False, 1), "mail_server"): 0.0,
        ((SCENARIO, "web_server", False, 2), "application_server"): 10.0,
        ((SCENARIO, "web_server", False, 2), "authentication_server"): 0.0,
        ((SCENARIO, "web_server", False, 2), "mail_server"): 0.0,
        (APP_STATE, "file_server"): 9.0,
        (APP_STATE, "database"): 2.0,
        (APP_STATE, "internal_server"): 1.0,
        ((SCENARIO, "file_server", False, 4), "database"): 10.0,
        ((SCENARIO, "file_server", False, 4), "mail_server"): 0.0,
        ((SCENARIO, "file_server", False, 4), "authentication_server"): 0.0,
        ((SCENARIO, "file_server", False, 4), "application_server"): 0.0,
        ((SCENARIO, "file_server", False, 4), "internal_server"): 0.0,
    })

    run_attack_evolution(
        scenario_name=SCENARIO, attempts=1, seed=5, q_table_path=str(q_path),
        output_dir=str(tmp_path / "adaptive"), topology_id="aae_v3_r2",
        adaptive_replanning=True, max_decisions=8,
    )
    events = json.loads((tmp_path / "adaptive" / "events.json").read_text(encoding="utf-8"))
    decisions = [e for e in events if e.get("event_type") == "decision_made"]
    completed = next(e for e in events if e.get("event_type") == "route_completed")

    app_decision = next(e for e in decisions if e["from_node"] == "application_server")
    assert app_decision["to_node"] == "file_server"
    assert completed["actual_path"] == [
        "attacker", "internet", "web_server", "application_server",
        "file_server", "database",
    ]
    assert all(e.get("observed_feedback") == "NOT_DETECTED"
               for e in events if e.get("event_type") == "feedback_observed")
