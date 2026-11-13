from collections import Counter
import json

import networkx as nx

from src.defense_model import DefenseOutcome, evaluate_event
from src.defense_model import SensorProfile
from src.baseline_policy import FixedBaselinePolicy
from src.network_model import (
    TOPOLOGY_V3_R2,
    build_network,
    topology_edges,
    topology_fingerprint,
)
from src.q_learning_agent import QLearningAgent
from src.session import SessionStream
from src.simulation_environment import SimulationEnvironment
from src.timeline import decision_events
from src.run_experiments import run_seed
from webui.network_map import render_map


def test_aae_v3_r2_has_the_approved_24_directed_edges_and_79_simple_paths():
    graph = build_network(TOPOLOGY_V3_R2)
    expected = set(topology_edges(TOPOLOGY_V3_R2))

    assert graph.number_of_nodes() == 9
    assert graph.number_of_edges() == 24
    assert set(graph.edges) == expected
    assert not graph.has_edge("web_server", "internal_server")
    assert list(graph.successors("database")) == []
    assert len(list(nx.all_simple_paths(graph, "attacker", "database"))) == 79
    assert graph.graph["topology_fingerprint"] == topology_fingerprint(TOPOLOGY_V3_R2)
    assert topology_fingerprint(TOPOLOGY_V3_R2) != topology_fingerprint("aae_v3")

    pairs = Counter(tuple(sorted(edge)) for edge in graph.edges)
    assert sum(count == 2 for count in pairs.values()) == 7


def test_cycle_revisits_are_recorded_and_stop_at_the_decision_limit():
    env = SimulationEnvironment(topology_id=TOPOLOGY_V3_R2, max_decisions=9, seed=4)
    state = env.reset()
    env.defense.sensors["Sensor A"] = SensorProfile(0.0, 0.0)
    env.defense.sensors["Sensor B"] = SensorProfile(0.0, 0.0)
    route = ["internet", "web_server", "authentication_server", "application_server"]
    route += ["internal_server", "authentication_server", "application_server",
              "internal_server", "authentication_server"]

    for target in route:
        state, _ = env.step(target)
        if state.episode_status != "active":
            break

    assert state.terminal_reason == "max_decisions"
    assert state.decision_count == 9
    assert [event["from_node"] for event in env.event_log[-5:]] == [
        "application_server", "internal_server", "authentication_server",
        "application_server", "internal_server",
    ]
    assert state.current_node == "authentication_server"


def test_learning_logs_cycle_edges_and_blocked_transition_keeps_origin(monkeypatch):
    class CyclingAgent(QLearningAgent):
        def __init__(self):
            super().__init__(alpha=0.5, gamma=0.0, epsilon=0.0,
                             epsilon_min=0.0, seed=2)
            self.mail_choices = 0

        def select_action(self, state, available_actions, training=True):
            node = state[1]
            preferred = {
                "attacker": "internet", "internet": "web_server",
                "web_server": "authentication_server",
                "authentication_server": "application_server",
                "application_server": "internal_server",
            }
            if node == "internal_server":
                self.mail_choices += 1
                action = "file_server" if self.mail_choices == 1 else "authentication_server"
            else:
                action = preferred[node]
            self.last_selection = {"reason": "greedy_q_maximum", "action": action}
            return action

    def blocked_on_file(self, sensor_id=None):
        if sensor_id == "Sensor B" and not getattr(self, "_r2_test_blocked", False):
            self._r2_test_blocked = True
            return evaluate_event(DefenseOutcome.BLOCKED, sensor_id)
        return evaluate_event(DefenseOutcome.NOT_DETECTED, sensor_id)

    monkeypatch.setattr("src.simulation_environment.build_defense", lambda *a, **kw: type(
        "Defense", (), {"reset": lambda self: None, "decide": blocked_on_file,
                        "disabled_sensors": set(), "effective_detect_prob": lambda self, sensor: 0.0,
                        "effective_block_prob": lambda self, sensor: 0.0}
    )())
    agent = CyclingAgent()
    result = SessionStream(
        agent, "balanced", attempts=1, seed=3, max_steps=8, learn=True,
        topology_id=TOPOLOGY_V3_R2,
    ).run_all()

    decisions = decision_events(result.events)
    assert any((event["from_node"], event["to_node"]) ==
               ("internal_server", "authentication_server") for event in decisions)
    response = next(event for event in result.events
                    if event.get("event_type") == "defense_responded"
                    and event.get("outcome") == "BLOCKED")
    assert response["from_node"] == "internal_server"
    assert response["attempted_node"] == "file_server"
    assert response["current_node_after"] == "internal_server"
    assert response["entered_node"] is None
    update = next(event for event in result.events
                  if event.get("event_type") == "q_updated"
                  and event.get("decision_id") == response["decision_id"])
    assert update["learning_update"] is True
    assert update["state_after"]["node"] == "internal_server"
    assert update["q_after"] != update["q_before"]
    assert result.summaries[0]["decision_count"] == 8


def test_circular_map_and_timeline_keep_r2_directionality():
    graph = build_network(TOPOLOGY_V3_R2)
    markup = render_map(topology_id=TOPOLOGY_V3_R2)
    edges = [
        (event["from_node"], event["to_node"])
        for event in decision_events([
            {"event_type": "decision", "event_index": index,
             "attempt": 1, "decision_id": str(index), "from_node": source,
             "to_node": target, "available_actions": [target],
             "outcome": "NOT_DETECTED", "transition_allowed": True,
             "state": {"scenario": "balanced", "node": source,
                       "defense_mode": False, "progress_steps": index}}
            for index, (source, target) in enumerate(graph.edges)
        ])
    ]

    assert len(edges) == 24
    assert set(edges) == set(graph.edges)
    for source, target in graph.edges:
        assert f'data-from="{source}" data-to="{target}"' in markup
    assert markup.count('class="edge inactive"') == 24
    assert markup.count(" Q") == 14  # two visibly separated curves per reciprocal pair


def test_r2_preserves_sensor_c_behavior_and_separates_experiment_outputs(tmp_path):
    disabled = SimulationEnvironment(
        topology_id=TOPOLOGY_V3_R2, sensor_c_enabled=False, seed=1,
    )
    assert disabled.graph.nodes["database"]["sensor"] == "Sensor C"
    assert "Sensor C" in disabled.defense.disabled_sensors

    enabled = SimulationEnvironment(
        topology_id=TOPOLOGY_V3_R2, sensor_c_enabled=True,
        sensor_c_detect_prob=1.0, sensor_c_block_prob=1.0, seed=1,
    )
    enabled.reset()
    enabled.defense.sensors["Sensor A"] = SensorProfile(0.0, 0.0)
    enabled.defense.sensors["Sensor B"] = SensorProfile(0.0, 0.0)
    for target in ("internet", "web_server", "authentication_server", "application_server"):
        enabled.step(target)
    state, outcome = enabled.step("database")
    assert outcome.outcome == DefenseOutcome.BLOCKED
    assert state.current_node == "application_server"

    output_root = tmp_path / "outputs" / "experiments_v3_r2"
    seed_dir = run_seed(
        91, output_root, episodes=1, eval_episodes=1, attack_attempts=1,
        max_steps=5, topology_id=TOPOLOGY_V3_R2,
    )
    manifest = json.loads((seed_dir / "manifest.json").read_text(encoding="utf-8"))
    metadata = json.loads((seed_dir / "training_scenario_aware" / "q_table.json.metadata.json").read_text(encoding="utf-8"))
    assert manifest["config"]["topology_id"] == TOPOLOGY_V3_R2
    assert manifest["config"]["structural_simple_paths_attacker_to_database"] == 79
    assert metadata["topology_id"] == TOPOLOGY_V3_R2

    import pytest
    with pytest.raises(FileExistsError):
        run_seed(91, output_root, episodes=1, eval_episodes=1,
                 attack_attempts=1, max_steps=5, topology_id=TOPOLOGY_V3_R2)


def test_fixed_baseline_uses_documented_priority_not_edge_order():
    policy = FixedBaselinePolicy()
    state = SimulationEnvironment(topology_id=TOPOLOGY_V3_R2).reset()
    state.current_node = "internet"
    assert policy.select_action(state, ["mail_server", "web_server"]) == "web_server"
    state.current_node = "internal_server"
    assert policy.select_action(state, ["application_server", "file_server", "database"]) == "database"
    state.current_node = "unexpected_node"
    assert policy.select_action(state, ["zeta", "alpha"]) == "alpha"
