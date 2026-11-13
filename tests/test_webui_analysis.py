import pandas as pd

from webui.analysis import (
    activity_series, analyze_attempt, network_metrics, outcome_counts,
    q_evolution_rows, route_diagram, sensor_effectiveness, sensor_gauges_html,
)
from webui.replay import compact_attempt_events
from webui.replay_inspector import decision_evidence
from webui.timeline_graph import build_timeline, build_timeline_lanes
from webui.replay_state import event_position, resolve_selection
from webui.charts import attack_activity_chart, q_dumbbell_chart
from webui.network_map import render_map


def _decision(index, source, target, allowed, *, outcome="NOT_DETECTED", **fields):
    return {
        "event_type": "decision",
        "attempt": 1,
        "event_index": index,
        "from_node": source,
        "to_node": target,
        "state": {"scenario": "test", "node": source, "previous_outcome": None, "steps": index},
        "transition_allowed": allowed,
        "outcome": outcome,
        "detected": outcome == "DETECTED",
        "reward": 1.0,
        **fields,
    }


def test_path_analysis_keeps_revisits_and_does_not_enter_blocked_destination():
    events = [
        _decision(1, "attacker", "internet", True),
        _decision(2, "internet", "web_server", False, outcome="BLOCKED"),
        _decision(3, "internet", "mail_server", True),
        _decision(4, "mail_server", "internet", True),
        _decision(5, "internet", "mail_server", True),
        {"event_type": "attempt_end", "attempt": 1, "reached_database": False,
         "final_node": "mail_server", "terminal_reason": "max_decisions"},
    ]

    result = analyze_attempt(events, 1)

    assert result["route"] == [
        "attacker", "internet", "mail_server", "internet", "mail_server",
    ]
    assert result["current_node"] == "mail_server"
    assert [event["event_index"] for event in result["blocked"]] == [2]
    assert [event["event_index"] for event in result["retries"]] == [5]
    assert result["nodes"][[row["node"] for row in result["nodes"]].index("web_server")]["visits"] == 0


def test_q_evolution_distinguishes_value_update_from_greedy_preference_change():
    events = [_decision(
        1, "internet", "mail_server", True,
        q_values_before={"web_server": 5.0, "mail_server": 2.0},
        selected_q_before=2.0,
        q_after=6.0,
    )]

    row = q_evolution_rows(events, 1)[0]

    assert row["q_before"] == 2.0
    assert row["q_after"] == 6.0
    assert row["greedy_before"] == "web_server"
    assert row["greedy_after"] == "mail_server"
    assert row["preference_changed"] is True


def test_compact_replay_isolates_attempt_and_points_to_latest_recorded_phase():
    events = [
        {"event_type": "attempt_start", "attempt": 8, "event_index": 1, "node": "attacker"},
        {"event_type": "decision_made", "attempt": 8, "event_index": 2,
         "decision_id": "d8", "from_node": "internet", "to_node": "web_server"},
        {"event_type": "defense_responded", "attempt": 8, "event_index": 3,
         "decision_id": "d8", "outcome": "BLOCKED", "detected": True,
         "transition_allowed": False},
        {"event_type": "attempt_start", "attempt": 9, "event_index": 4, "node": "attacker"},
        {"event_type": "decision_made", "attempt": 9, "event_index": 5,
         "decision_id": "d9", "from_node": "internet", "to_node": "mail_server"},
    ]

    rows = compact_attempt_events(events, 8)

    assert [row["event_type"] for row in rows] == ["attempt_start", "decision"]
    assert rows[-1]["event_index"] == 3
    assert rows[-1]["strip_kind"] == "blocked"
    assert rows[-1]["transition_allowed"] is False


def test_compact_replay_preserves_pending_and_detected_successful_decision():
    events = [
        {"event_type": "attempt_start", "attempt": 8, "event_index": 1},
        {"event_type": "decision_made", "attempt": 8, "event_index": 2,
         "decision_id": "pending", "from_node": "internet", "to_node": "web_server"},
        {"event_type": "decision_made", "attempt": 8, "event_index": 3,
         "decision_id": "detected", "from_node": "web_server", "to_node": "mail_server"},
        {"event_type": "defense_responded", "attempt": 8, "event_index": 4,
         "decision_id": "detected", "outcome": "DETECTED", "detected": True,
         "transition_allowed": True},
    ]

    rows = compact_attempt_events(events, 8)

    assert [(row["event_index"], row["strip_kind"]) for row in rows[1:]] == [
        (2, "attempted"), (4, "detected_moved"),
    ]


def test_connected_timeline_groups_recorded_decision_phases_in_order():
    events = [
        {"event_type": "attempt_start", "attempt": 1, "event_index": 1,
         "node": "attacker"},
        {"event_type": "decision_made", "attempt": 1, "event_index": 2,
         "decision_id": "d1", "from_node": "attacker", "to_node": "internet"},
        {"event_type": "defense_responded", "attempt": 1, "event_index": 3,
         "decision_id": "d1", "from_node": "attacker", "requested_node": "internet",
         "outcome": "BLOCKED", "transition_allowed": False},
        {"event_type": "q_updated", "attempt": 1, "event_index": 4,
         "decision_id": "d1", "learning_update": True},
        {"event_type": "attempt_end", "attempt": 1, "event_index": 5,
         "reached_database": False, "final_node": "attacker",
         "terminal_reason": "max_decisions", "total_reward": 0.0},
        {"event_type": "attempt_start", "attempt": 2, "event_index": 6,
         "node": "attacker"},
    ]

    groups = build_timeline(events, 1)

    assert [group["label"] for group in groups] == ["Start", "Decision 1", "Decision limit"]
    assert [phase["i"] for phase in groups[1]["phases"]] == [2, 3, 4]
    assert [phase["kind"] for phase in groups[1]["phases"]] == ["choice", "blocked", "q_update"]
    assert all(phase["i"] != 6 for group in groups for phase in group["phases"])


def test_dashboard_helpers_report_recorded_activity_and_sensor_denominators():
    decisions = [
        _decision(2, "internet", "mail_server", True, outcome="DETECTED",
                  detected=True, learning_update=True, sensor_id="Sensor A"),
        _decision(4, "mail_server", "internet", False, outcome="BLOCKED",
                  detected=True, learning_update=False, sensor_id="Sensor A"),
    ]
    activity = activity_series(decisions)
    sensors = sensor_effectiveness(decisions, "aae_v3_r2", sensor_c_enabled=False)
    gauges = sensor_gauges_html(sensors)

    assert max(row["count"] for row in activity if row["series"] == "Blocks") == 1
    sensor_a = next(row for row in sensors if row["sensor"] == "Sensor A")
    sensor_c = next(row for row in sensors if row["sensor"] == "Sensor C")
    assert (sensor_a["detected"], sensor_a["blocked"], sensor_a["attempts"]) == (2, 1, 2)
    assert sensor_c["status"] == "Disabled" and sensor_c["detection_rate"] is None
    assert "N/A" in gauges and "2 / 2 transitions" in gauges


def test_results_helpers_keep_blocked_edge_out_of_visited_route_and_map_counts():
    decisions = [
        _decision(2, "attacker", "internet", True),
        _decision(3, "internet", "web_server", False, outcome="BLOCKED"),
    ]
    result = analyze_attempt(decisions, 1)
    nodes, edges = network_metrics(decisions, "aae_v3_r2", [1], successful_attempts=[1])
    markup = route_diagram(result)
    network_markup = render_map(
        topology_id="aae_v3_r2",
        edge_metrics={
            ("attacker", "internet"): edges[("attacker", "internet")],
            ("internet", "web_server"): edges[("internet", "web_server")],
        },
    )

    assert result["route"] == ["attacker", "internet"]
    assert edges[("internet", "web_server")]["blocked"] == 1
    assert edges[("attacker", "internet")]["reached_database"] == 1
    assert nodes["web_server"]["visits"] == 0
    assert "BLOCKED" in markup and "Web Server" in markup
    assert "exposure-reached" in network_markup and "exposure-blocked" in network_markup
    assert "--edge-width:" in network_markup
    assert outcome_counts(decisions) == [{"outcome": "Outcome unavailable", "attempts": 1}]


def test_multi_attempt_timeline_builds_stacked_lanes_with_variable_lengths():
    events = [
        {"event_type": "attempt_start", "attempt": 1, "event_index": 1,
         "node": "attacker"},
        {"event_type": "decision_made", "attempt": 1, "event_index": 2,
         "decision_id": "d1", "decision_count": 1, "from_node": "attacker",
         "to_node": "internet", "available_actions": ["internet"]},
        {"event_type": "defense_responded", "attempt": 1, "event_index": 3,
         "decision_id": "d1", "decision_count": 1, "from_node": "attacker",
         "requested_node": "internet", "outcome": "BLOCKED", "detected": True,
         "transition_allowed": False, "current_node_after": "attacker"},
        {"event_type": "q_updated", "attempt": 1, "event_index": 4,
         "decision_id": "d1", "decision_count": 1, "learning_update": True,
         "q_before": 0.2, "q_after": -0.1},
        {"event_type": "attempt_end", "attempt": 1, "event_index": 5,
         "reached_database": False, "final_node": "attacker",
         "terminal_reason": "max_decisions", "total_reward": -2.0},
        {"event_type": "attempt_start", "attempt": 2, "event_index": 6,
         "node": "attacker"},
    ]

    lanes = build_timeline_lanes(events, 2, 6, strategy_indices={2})

    assert [lane["attempt"] for lane in lanes] == [1, 2]
    first, second = lanes
    assert len(first["groups"]) == 3  # start, one grouped decision, real terminal
    assert [phase["i"] for phase in first["groups"][1]["phases"]] == [2, 3, 4]
    assert [phase["kind"] for phase in first["groups"][1]["phases"]] == [
        "choice", "blocked", "q_update",
    ]
    assert first["features"]["detection"] and first["features"]["block"]
    assert first["groups"][1]["phases"][0]["strategy_change"] is True
    assert second["outcome"] == "Outcome not recorded"
    assert second["outcome_kind"] == "unknown"
    assert len(second["groups"]) == 1  # no synthetic stopped marker
    assert second["groups"][0]["selected"] is True


def test_decision_marker_prioritizes_block_and_attaches_detection_and_q_evidence():
    events = [
        {"event_type": "attempt_start", "attempt": 1, "event_index": 1,
         "node": "attacker"},
        {"event_type": "decision_made", "attempt": 1, "event_index": 2,
         "decision_id": "d1", "decision_count": 1, "from_node": "mail_server",
         "to_node": "file_server", "selected_q_before": 2.4},
        {"event_type": "defense_responded", "attempt": 1, "event_index": 3,
         "decision_id": "d1", "decision_count": 1, "from_node": "mail_server",
         "requested_node": "file_server", "outcome": "BLOCKED", "detected": True,
         "transition_allowed": False, "current_node_after": "mail_server",
         "sensor_id": "Sensor B", "reward": -5.0},
        {"event_type": "q_updated", "attempt": 1, "event_index": 4,
         "decision_id": "d1", "decision_count": 1, "learning_update": True,
         "q_before": 2.4, "q_after": 1.85},
        {"event_type": "decision_made", "attempt": 1, "event_index": 5,
         "decision_id": "d2", "decision_count": 2, "from_node": "mail_server",
         "to_node": "internal_server"},
        {"event_type": "defense_responded", "attempt": 1, "event_index": 6,
         "decision_id": "d2", "decision_count": 2, "from_node": "mail_server",
         "requested_node": "internal_server", "outcome": "DETECTED", "detected": True,
         "transition_allowed": True, "current_node_after": "internal_server"},
        {"event_type": "attempt_end", "attempt": 1, "event_index": 7,
         "reached_database": False, "final_node": "internal_server",
         "terminal_reason": "max_decisions", "steps": 2, "total_reward": -2.0},
    ]

    lane = build_timeline_lanes(events, 1, 4, strategy_indices={})[0]
    blocked, detected = lane["groups"][1:3]

    assert len(lane["groups"]) == 4  # start, two decisions, recorded terminal
    assert blocked["role"] == "decision" and blocked["kind"] == "blocked"
    assert blocked["i"] == 3  # primary marker selects the defense response
    assert blocked["detected"] and blocked["blocked"]
    assert blocked["position"] == blocked["source_position"] == "mail_server"
    assert blocked["q_update"] and blocked["q_index"] == 4
    assert (blocked["q_before"], blocked["q_after"]) == (2.4, 1.85)
    assert [phase["i"] for phase in blocked["phases"]] == [2, 3, 4]
    assert detected["kind"] == "detected_move"
    assert detected["position"] == "internal_server"
    assert lane["outcome"] == "Decision limit reached"
    assert lane["reward"] == -2.0


def test_incomplete_lane_has_no_synthetic_terminal_or_reward():
    events = [
        {"event_type": "attempt_start", "attempt": 7, "event_index": 1,
         "node": "attacker"},
        {"event_type": "decision_made", "attempt": 7, "event_index": 2,
         "decision_id": "pending", "from_node": "internet", "to_node": "web_server"},
    ]

    lane = build_timeline_lanes(events, 7, 2)[0]

    assert lane["outcome"] == "Outcome not recorded"
    assert lane["reward"] is None
    assert lane["complete"] is False
    assert [group["role"] for group in lane["groups"]] == ["start", "decision"]
    assert lane["groups"][1]["decision_index"] is None
    assert lane["groups"][1]["kind"] == "pending"


def test_feedback_inspector_links_block_q_update_and_the_actual_next_choice():
    events = [
        {"event_type": "decision_made", "attempt": 3, "event_index": 10,
         "decision_id": "d1", "decision_count": 1, "from_node": "mail_server",
         "to_node": "file_server", "selected_q_before": 2.4},
        {"event_type": "defense_responded", "attempt": 3, "event_index": 11,
         "decision_id": "d1", "from_node": "mail_server", "requested_node": "file_server",
         "outcome": "BLOCKED", "detected": True, "transition_allowed": False,
         "current_node_after": "mail_server", "reward": -5.0},
        {"event_type": "q_updated", "attempt": 3, "event_index": 12,
         "decision_id": "d1", "q_before": 2.4, "q_after": 1.85,
         "learning_update": True},
        {"event_type": "decision_made", "attempt": 3, "event_index": 13,
         "decision_id": "d2", "decision_count": 2, "from_node": "mail_server",
         "to_node": "internal_server"},
    ]

    evidence = decision_evidence(
        events, events[2], {"changes": []},
    )

    assert evidence["action"] == "Mail Server → File Server"
    assert evidence["defense"] == "Detected + blocked"
    assert evidence["position_text"] == "Remained at Mail Server"
    assert evidence["learning"] == "Q 2.400 → 1.850"
    assert evidence["preference"] == "Q update recorded · no verified preferred-action change"
    assert evidence["next_action"] == "Mail Server → Internal Server"
    assert evidence["next_event_index"] == 13


def test_shared_replay_selection_normalizes_attempt_and_event_without_mixing_runs():
    events = [
        {"attempt": 1, "event_index": 1, "event_type": "attempt_start"},
        {"attempt": 2, "event_index": 1, "event_type": "attempt_start"},
        {"attempt": 2, "event_index": 4, "event_type": "decision"},
    ]

    selection = resolve_selection(events, "2", 4)

    assert selection == {"attempt": 2, "index": 4}
    assert event_position(events, selection["attempt"], selection["index"]) == 2
    assert resolve_selection(events, 2, 999) == {"attempt": 2, "index": 1}


def test_activity_and_q_charts_include_recorded_markers_tooltips_and_axes():
    decisions = [
        _decision(2, "internet", "mail_server", True, outcome="DETECTED",
                  detected=True, learning_update=True, q_values_before={"mail_server": 0.2},
                  selected_q_before=0.2, q_after=0.5, reward=1.0),
        _decision(4, "mail_server", "database", True, outcome="BLOCKED",
                  detected=True, learning_update=False, reward=-1.0),
    ]
    events = decisions + [{"event_type": "attempt_end", "attempt": 1, "event_index": 5,
                           "reached_database": True}]
    activity = pd.DataFrame(activity_series(decisions))
    activity_spec = attack_activity_chart(
        activity, events,
        {"Successful moves": "#00ffff", "Detections": "#ffff00",
         "Blocks": "#ff0000", "Q updates": "#aa00ff"},
    ).to_dict()
    q_spec = q_dumbbell_chart(pd.DataFrame([{
        "event_index": 2, "action": "mail_server", "action_label": "Mail Server",
        "outcome": "DETECTED", "reward": 1.0, "q_before": 0.2, "q_after": 0.5,
    }])).to_dict()

    assert len(activity_spec["layer"]) == 3
    assert "Database reached" in str(activity_spec)
    assert q_spec["layer"][0]["encoding"]["x2"]["field"] == "q_after"
    assert "Recorded update" in str(q_spec)
