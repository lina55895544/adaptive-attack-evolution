"""Regression checks against an existing, read-only versioned experiment log."""

import json

import pytest

from webui.sources import load_source, source_options
from webui.timeline_graph import build_timeline_lanes


def test_v3_r2_saved_trace_preserves_real_decisions_rewards_and_block_revisit():
    source = next((option for option in source_options()
                   if option["kind"] == "historical"
                   and option["key"].startswith("hist:v3 r2")
                   and ":42:a_strong_b_weak" in option["key"]), None)
    if source is None:
        pytest.skip("the versioned seed-42 v3_r2 trace is not present in this checkout")

    events = load_source(source)["events"]
    lanes = build_timeline_lanes(events)
    # Exercise the same JSON boundary used by the custom component. Decision
    # groups must survive serialization without losing their event identities.
    payload_lanes = json.loads(json.dumps(lanes))
    assert payload_lanes == lanes
    lanes = payload_lanes
    by_attempt = {lane["attempt"]: lane for lane in lanes}

    # These are real records in the read-only experiment output. No fixture event
    # is added to the saved source or returned event list.
    assert len(lanes) == 50
    successful = by_attempt[1]
    assert successful["decision_count"] == 4
    assert [group["decision_index"] for group in successful["groups"]
            if group["role"] == "decision"] == [1, 2, 3, 4]
    assert successful["reward"] == 12.0
    assert successful["groups"][-1]["kind"] == "success"

    blocked_then_continued = by_attempt[3]
    decisions = [group for group in blocked_then_continued["groups"]
                 if group["role"] == "decision"]
    assert [group["kind"] for group in decisions] == [
        "move", "detected_move", "blocked", "move", "move",
    ]
    assert decisions[2]["position"] == decisions[2]["source_position"]
    assert decisions[2]["q_update"] and decisions[2]["q_index"] is not None
    assert decisions[3]["decision_index"] == 4  # the attempt continued after blocking
    assert blocked_then_continued["outcome"] == "Reached Database"
    assert blocked_then_continued["reward"] == 7.0

    shared_axis_max = max(lane["max_decision"] for lane in lanes)
    assert shared_axis_max >= max(group["decision_index"] for group in decisions)


def test_timeline_component_uses_a_fresh_frontend_schema_name():
    from pathlib import Path
    import webui.timeline_graph as graph

    source = Path(graph.__file__).read_text(encoding="utf-8")
    assert 'declare_component("aae_timeline_v2"' in source
