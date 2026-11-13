"""The live Simulation source is a temporary, event-exact Timeline source."""

from src.baseline_policy import RandomBaselinePolicy
from src.session import SessionStream
from webui.replay_state import event_position, resolve_selection
from webui.runs import summarize
from webui.sources import load_source, source_options
from webui.timeline_graph import build_timeline_lanes
from webui.viewer import timeline_handoff


def _partial_live_view():
    stream = SessionStream(
        RandomBaselinePolicy(seed=4), "balanced", attempts=1, seed=4,
        max_steps=3, run_id="live-handoff-test",
    )
    events = [stream.next_event()]
    return stream, {
        "mode": "live", "run_id": stream.run_id, "started_at": "2026-11-13T00:00:00Z",
        "scenario": "balanced", "config": {
            "run_id": stream.run_id, "scenario": "balanced", "policy": "random",
            "seed": 4, "topology_id": "aae_v1", "temporary_session_run": True,
        },
        "events": events, "cursor": 0, "done": False,
    }


def test_live_snapshot_contains_only_real_recorded_events_and_is_in_progress(tmp_path):
    stream, view = _partial_live_view()
    options = source_options(
        results_root=tmp_path / "no-experiments",
        session_runs=[{"run_id": view["run_id"], "view": view, "is_current": True}],
    )
    option = next(item for item in options if item["kind"] == "session")
    loaded = load_source(option)

    assert option["label"].startswith("Current Simulation Run · in progress")
    assert loaded["events"] == [stream.result.events[0]]
    assert loaded["config"]["session_only"] is True
    assert loaded["config"]["session_status"] == "in_progress"
    assert "only events recorded so far" in loaded["note"]
    assert summarize(loaded["events"])["attempts"] == 1
    lane, = build_timeline_lanes(loaded["events"], in_progress_attempt=1)
    assert lane["outcome"] == "In progress"
    assert lane["outcome_kind"] == "in_progress"
    assert lane["event_count"] == len(loaded["events"])


def test_live_handoff_resolves_exact_attempt_and_event_without_replaying():
    stream, view = _partial_live_view()
    # Advance the real engine until it emits a decision, preserving exactly the
    # events the Simulation viewer would have pulled so far.
    while len(view["events"]) < 3:
        event = stream.next_event()
        if event is None:
            break
        view["events"].append(event)
    view["cursor"] = len(view["events"]) - 1
    current = view["events"][view["cursor"]]
    handoff = timeline_handoff(view)
    selection = resolve_selection(view["events"], handoff["attempt"], handoff["event_index"])

    assert handoff["source_key"] == "session:live-handoff-test"
    assert selection == {"attempt": current["attempt"], "index": current["event_index"]}
    assert event_position(view["events"], selection["attempt"], selection["index"]) == view["cursor"]
    assert stream.result.events == view["events"]
