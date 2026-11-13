"""Timeline, network map and saved runs reconstruct the recorded events exactly."""

import json
from pathlib import Path

import pandas as pd
import pytest

from src.attack_evolution import run_attack_evolution
from src.network_model import build_network, TOPOLOGY_V2
from src.q_learning_agent import QLearningAgent
from src.session import run_session
from src.timeline import (
    attempt_path,
    decision_events,
    describe,
    events_from_attempt_log,
    filter_events,
)
from webui.network_map import layout, node_states, render_map
from webui.runs import list_runs, load_run_events, map_view, save_run

TRAINED = "outputs/training_multiscenario/q_table.json"


def _decisions(events):
    return decision_events(events)


def test_timeline_from_attempt_log_matches_the_engine_trace(tmp_path):
    """Rebuilding events from the CSV log gives the same transitions as the engine."""
    run_attack_evolution(
        scenario_name="a_strong_b_weak",
        attempts=12,
        seed=42,
        q_table_path=TRAINED,
        output_dir=str(tmp_path),
    )
    log = pd.read_csv(tmp_path / "attempt_log.csv")
    summary = pd.read_csv(tmp_path / "attempt_summary.csv")
    rebuilt = _decisions(events_from_attempt_log(log, summary, learning=True,
                                                 alpha=0.1, gamma=0.95))

    agent = QLearningAgent(alpha=0.1, gamma=0.95, epsilon=0.0, epsilon_min=0.0,
                           seed=42, scenario_aware=True)
    agent.load(TRAINED)
    engine = _decisions(run_session(agent, "a_strong_b_weak", attempts=12, seed=42,
                                    learn=True).events)

    assert len(rebuilt) == len(engine)
    for a, b in zip(rebuilt, engine):
        assert (a["attempt"], a["from_node"], a["to_node"], a["outcome"]) == (
            b["attempt"], b["from_node"], b["to_node"], b["outcome"])
        assert a["reward"] == pytest.approx(b["reward"])
        assert a["q_after"] == pytest.approx(b["q_after"])
        assert a["terminated"] == b["terminated"]


def test_attempt_path_reconstructs_the_route_and_block():
    agent = QLearningAgent(alpha=0.1, gamma=0.95, epsilon=0.0, epsilon_min=0.0,
                           seed=42, scenario_aware=True)
    agent.load(TRAINED)
    result = run_session(agent, "a_strong_b_weak", attempts=60, seed=2026, learn=True)

    blocked_attempt = next(
        s["attempt"] for s in result.summaries if s["blocked_transitions"] > 0
    )
    nodes, blocked_at, decisions = attempt_path(result.events, blocked_attempt)

    assert blocked_at is not None
    assert blocked_at not in nodes
    blocked_decisions = [d for d in decisions if d["outcome"] == "BLOCKED"]
    assert all(d["current_node_after"] == d["from_node"] for d in blocked_decisions)
    assert any(d["outcome"] == "BLOCKED" for d in decisions)


def test_filters_keep_only_requested_events():
    agent = QLearningAgent(alpha=0.1, gamma=0.95, epsilon=0.0, epsilon_min=0.0,
                           seed=42, scenario_aware=True)
    agent.load(TRAINED)
    events = run_session(agent, "a_strong_b_weak", attempts=20, seed=7, learn=False).events

    kept = filter_events(events, attempts={3}, outcomes={"BLOCKED"},
                         event_types={"decision_made", "defense_responded"})

    assert all(e["attempt"] == 3 for e in kept)
    assert all(e.get("outcome") == "BLOCKED" for e in kept if e["event_type"] == "defense_responded")


def test_map_nodes_come_from_the_network_model_and_have_distinct_positions():
    positions, height, depth = layout()

    assert set(positions) == set(build_network().nodes)
    assert len(set(positions.values())) == len(positions), "nodes must not overlap"
    assert depth["attacker"] == 0
    assert height > 0


def test_v2_map_uses_all_engine_nodes_without_collisions():
    graph = build_network(TOPOLOGY_V2)
    positions, _, _ = layout(graph)
    assert set(positions) == set(graph.nodes)
    assert len(set(positions.values())) == len(positions)
    markup = render_map(topology_id=TOPOLOGY_V2)
    for node in graph.nodes:
        assert node.replace("_", " ").capitalize() in markup


def test_node_states_only_mark_what_the_events_show():
    states = node_states(["attacker", "internet", "web_server"], blocked_at="server_b",
                         reached_database=False, current="web_server")

    assert states["web_server"] == "current"
    assert states["internet"] == "visited"
    assert states["server_b"] == "blocked_target"
    assert "database" not in states
    assert "internal_server" not in states


def test_sensor_alert_is_drawn_only_when_recorded():
    without = render_map(scenario="a_strong_b_weak", route=["attacker"], alerts=[])
    with_alert = render_map(scenario="a_strong_b_weak", route=["attacker"],
                            alerts=["server_b"])

    assert without.count('class="sensor alert"') == 0
    assert with_alert.count('class="sensor alert"') == 1


def test_map_view_of_a_blocked_attempt_shows_the_block():
    agent = QLearningAgent(alpha=0.1, gamma=0.95, epsilon=0.0, epsilon_min=0.0,
                           seed=42, scenario_aware=True)
    agent.load(TRAINED)
    result = run_session(agent, "a_strong_b_weak", attempts=60, seed=2026, learn=True)
    attempt = next(s["attempt"] for s in result.summaries if s["blocked_transitions"] > 0)
    blocked_event = next(e for e in decision_events(result.events)
                         if e["attempt"] == attempt and e["outcome"] == "BLOCKED")
    last = next(e["event_index"] for e in result.events
                if e.get("decision_id") == blocked_event["decision_id"]
                and e["event_type"] == "defense_responded")

    view = map_view(result.events, attempt, last)

    assert view["blocked_at"]
    assert view["selected_edge"][1] == view["blocked_at"]
    html = render_map(scenario=result.scenario, route=view["route"],
                      blocked_at=view["blocked_at"], selected_edge=view["selected_edge"])
    import re

    classes = re.findall(r'<path class="([^"]*)"', html)
    assert any("selected" in c and "blocked" in c for c in classes)  # the blocked transition is selected


def test_timeline_does_not_reveal_defense_result_before_response_event():
    agent = QLearningAgent(alpha=0.1, gamma=0.95, epsilon=0.0, epsilon_min=0.0,
                           seed=42, scenario_aware=True)
    agent.load(TRAINED)
    result = run_session(agent, "a_strong_b_weak", attempts=60, seed=2026, learn=True)
    response = next(e for e in result.events
                    if e["event_type"] == "defense_responded" and e["outcome"] == "BLOCKED")
    choice = next(e for e in result.events
                  if e["event_type"] == "decision_made"
                  and e["decision_id"] == response["decision_id"])
    before = map_view(result.events, response["attempt"], choice["event_index"])
    after = map_view(result.events, response["attempt"], response["event_index"])
    assert before["blocked_at"] is None
    assert after["blocked_at"] == response["requested_node"]
    assert after["route"][-1] == response["from_node"]


def test_pending_decision_highlights_the_requested_edge_without_showing_a_response():
    agent = QLearningAgent(alpha=0.1, gamma=0.95, epsilon=0.0, epsilon_min=0.0,
                           seed=42, scenario_aware=True)
    agent.load(TRAINED)
    events = run_session(agent, "balanced", attempts=1, seed=3, learn=False).events
    choice = next(event for event in events if event["event_type"] == "decision_made")

    view = map_view(events, choice["attempt"], choice["event_index"])
    markup = render_map(
        topology_id="aae_v1", route=view["route"], current=view["current"],
        selected_edge=view["selected_edge"], selected_kind=view["selected_kind"],
        blocked_at=view["blocked_at"],
    )

    assert view["selected_edge"] == (choice["from_node"], choice["to_node"])
    assert view["selected_kind"] == "PENDING"
    assert view["current"] == choice["from_node"]
    assert view["blocked_at"] is None
    assert " selected pending" in markup
    assert 'class="blocked-marker"' not in markup


def test_saved_run_round_trips_and_is_never_overwritten(tmp_path):
    agent = QLearningAgent(alpha=0.1, gamma=0.95, epsilon=0.0, epsilon_min=0.0,
                           seed=42, scenario_aware=True)
    agent.load(TRAINED)
    result = run_session(agent, "a_strong_b_weak", attempts=5, seed=1, learn=True,
                         run_id="test-run-1")

    folder = save_run(result, {"policy": "test"}, root=tmp_path, source_table=TRAINED)

    assert json.loads((folder / "events.json").read_text(encoding="utf-8")) == json.loads(
        json.dumps(result.events))
    runs = list_runs(tmp_path)
    assert [name for name, _, _ in runs] == ["test-run-1"]
    assert runs[0][1]["source_table_sha256"]
    assert load_run_events(folder) == json.loads(json.dumps(result.events))
    with pytest.raises(FileExistsError):
        save_run(result, {"policy": "test"}, root=tmp_path)


def test_listing_skips_folders_without_run_json(tmp_path):
    (tmp_path / "not_a_run").mkdir()
    assert list_runs(tmp_path) == []


def test_playback_source_is_the_recorded_sequence_not_a_new_run(tmp_path):
    """Replaying saved events yields exactly the events that were saved."""
    agent = QLearningAgent(alpha=0.1, gamma=0.95, epsilon=0.0, epsilon_min=0.0,
                           seed=42, scenario_aware=True)
    agent.load(TRAINED)
    result = run_session(agent, "balanced", attempts=8, seed=3, learn=False, run_id="pb")
    folder = save_run(result, {}, root=tmp_path)

    replayed = load_run_events(folder)

    assert [e["event_index"] for e in replayed] == [e["event_index"] for e in result.events]
    assert _decisions(replayed) == json.loads(json.dumps(_decisions(result.events)))
