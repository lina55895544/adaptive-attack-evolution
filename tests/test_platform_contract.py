"""Platform contract: scenario labels, run status, and failure handling."""

import pytest

from src.scenarios import TEST_SCENARIOS, TRAIN_SCENARIOS
from webui import viewer
from webui.scenario_info import describe_profile, scenario_profile


def test_split_labels_follow_the_scenario_lists():
    for name in TRAIN_SCENARIOS:
        assert scenario_profile(name)["split"] == "training"
    for name in TEST_SCENARIOS:
        assert scenario_profile(name)["split"] == "held-out"


def test_route_sensitivity_is_computed_from_the_sensors():
    assert scenario_profile("balanced")["route_invariant"] is True
    assert scenario_profile("weak_both")["route_invariant"] is True
    assert scenario_profile("tightening")["route_invariant"] is True
    assert scenario_profile("a_strong_b_weak")["route_sensitive"] is True
    assert scenario_profile("b_very_strong")["route_sensitive"] is True


@pytest.mark.parametrize("name, expected", [
    # Blocking probability = P(detected) * P(blocked | detected), from src/scenarios.py.
    ("a_strong_b_weak", "server_b"),     # A 0.24 vs B 0.02
    ("b_strong_a_weak", "internal_server"),
    ("a_very_strong", "server_b"),       # A 0.475 vs B 0.0525
    ("b_very_strong", "internal_server"),
    ("balanced", None),                  # identical sensors
    ("weak_both", None),
])
def test_expected_route_is_the_lower_configured_blocking_route(name, expected):
    assert scenario_profile(name)["expected_route"] == expected


def test_description_states_the_defensive_character():
    text = describe_profile(scenario_profile("balanced"))
    assert "Training scenario" in text and "cannot change the outcome" in text
    assert "rises by 0.3" in describe_profile(scenario_profile("tightening"))


def test_unknown_scenario_is_rejected():
    with pytest.raises(ValueError):
        scenario_profile("not_a_scenario")


def _live(**overrides):
    view = {"mode": "live", "events": [], "cursor": -1, "done": False,
            "playing": False, "error": None, "follow": True}
    view.update(overrides)
    return view


def test_run_status_states_for_a_live_run():
    assert viewer.run_status(None) == "ready"
    assert viewer.run_status(_live()) == "ready"
    assert viewer.run_status(_live(events=[{}], cursor=0, playing=True)) == "running"
    assert viewer.run_status(_live(events=[{}], cursor=0, playing=False)) == "paused"
    assert viewer.run_status(_live(events=[{}], cursor=0, done=True)) == "completed"
    assert viewer.run_status(_live(events=[{}], error="boom", done=True)) == "failed"


def test_run_status_for_a_recorded_run():
    base = {"mode": "playback", "events": [{}, {}], "error": None}
    assert viewer.run_status({**base, "cursor": 0, "done": True, "playing": False}) == "paused"
    assert viewer.run_status({**base, "cursor": 1, "done": True, "playing": False}) == "completed"


class _ExplodingStream:
    def next_event(self):
        raise RuntimeError("engine fault")


def test_engine_failure_is_recorded_not_silent():
    view = _live(stream=_ExplodingStream(), factory=None)

    viewer._pull(view, 1)

    assert view["error"] == "RuntimeError: engine fault"
    assert view["done"] is True and view["playing"] is False
    assert viewer.run_status(view) == "failed"


def test_pull_stops_at_the_end_of_the_engine_and_marks_completed():
    class _Two:
        def __init__(self):
            self.left = [{"event_index": 0}, {"event_index": 1}]

        def next_event(self):
            return self.left.pop(0) if self.left else None

    view = _live(stream=_Two(), factory=None)

    viewer._pull(view, 5)

    assert [e["event_index"] for e in view["events"]] == [0, 1]
    assert view["done"] is True
    assert viewer.run_status(view) == "completed"
