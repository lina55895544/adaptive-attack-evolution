"""Payload behind the graphical timeline and the inspector's recorded values."""

from webui.timeline_graph import build_lanes, inspector_pairs


def _run():
    return [
        {"event_type": "attempt_start", "attempt": 1, "node": "attacker", "scenario": "s", "event_index": 0},
        {"event_type": "decision", "attempt": 1, "from_node": "attacker", "to_node": "internet",
         "outcome": "NOT_DETECTED", "reward": 1.0, "learning_update": True, "terminated": False,
         "transition_allowed": True, "event_index": 1, "step": 1, "terminal_reason": "",
         "available_actions": ["internet"]},
        {"event_type": "decision", "attempt": 1, "from_node": "internet", "to_node": "web_server",
         "outcome": "BLOCKED", "reward": -5.0, "learning_update": False, "terminated": True,
         "transition_allowed": False, "event_index": 2, "step": 2, "terminal_reason": "blocked",
         "available_actions": []},
        {"event_type": "attempt_end", "attempt": 1, "final_node": "internet", "terminal_reason": "blocked",
         "reached_database": False, "total_reward": -4.0, "steps": 2, "event_index": 3},
        {"event_type": "attempt_start", "attempt": 2, "node": "attacker", "scenario": "s", "event_index": 4},
        {"event_type": "decision", "attempt": 2, "from_node": "attacker", "to_node": "database",
         "outcome": "NOT_DETECTED", "reward": 11.0, "learning_update": False, "terminated": True,
         "transition_allowed": True, "event_index": 5, "step": 1, "terminal_reason": "reached_database",
         "available_actions": []},
        {"event_type": "attempt_end", "attempt": 2, "final_node": "database", "terminal_reason": "reached_database",
         "reached_database": True, "total_reward": 11.0, "steps": 1, "event_index": 6},
    ]


def test_lanes_group_visible_events_by_attempt_in_order():
    events = _run()
    visible = [e for e in events if e["attempt"] == 1]
    lanes = build_lanes(events, visible)

    assert [lane["attempt"] for lane in lanes] == [1]
    assert [ev["i"] for ev in lanes[0]["events"]] == [0, 1, 2, 3]


def test_marker_kinds_come_from_recorded_fields():
    lanes = build_lanes(_run(), _run())
    kinds = {ev["i"]: ev["kind"] for lane in lanes for ev in lane["events"]}

    assert kinds[0] == "start"
    assert kinds[1] == "move"
    assert kinds[2] == "blocked"
    assert kinds[3] == "stop"
    assert kinds[5] == "move"
    assert kinds[6] == "success"


def test_learning_flag_only_on_decisions_with_a_recorded_update():
    lanes = build_lanes(_run(), _run())
    learn = {ev["i"]: ev["learn"] for lane in lanes for ev in lane["events"]}

    assert learn[1] is True
    assert learn[2] is False
    assert learn[0] is False


def test_attempt_summary_comes_from_the_full_run_even_when_filtered():
    events = _run()
    visible = [e for e in events if e["event_type"] == "decision"]  # the attempt end is filtered out
    lane = build_lanes(events, visible)[0]

    assert lane["outcome"].startswith("stopped at internet")
    assert lane["reward"] == -4.0


def test_missing_summary_is_reported_not_invented():
    events = [e for e in _run() if e["event_type"] != "attempt_end"]
    lane = build_lanes(events, events)[0]

    assert lane["outcome"] == "outcome not recorded"
    assert lane["reward"] is None


def test_inspector_marks_missing_values_and_keeps_zero_visible():
    decision = {
        "event_type": "decision", "from_node": "a", "to_node": "b", "outcome": "NOT_DETECTED",
        "transition_allowed": True, "reward": 0.0, "learning_update": False, "terminated": False,
        "terminal_reason": None, "sensor_id": None, "available_actions": [],
    }
    pairs = dict(inspector_pairs(decision))

    assert pairs["Reward"] == "+0.0"
    assert pairs["Terminal reason"] == "Not available"
    assert pairs["Sensor"] == "none recorded for this source"
    assert pairs["Available next nodes"] == "Not available"
