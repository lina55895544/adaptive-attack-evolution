"""Timeline search and filter behaviour: pure helper and the page's controls."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from src.timeline import search_events
from webui.sources import source_options

ROOT = Path(__file__).resolve().parents[1]
TIMELINE = "pages/3_Timeline_Analysis.py"


def _events():
    return [
        {"event_type": "attempt_start", "attempt": 1, "node": "attacker", "event_index": 0},
        {"event_type": "decision", "attempt": 1, "from_node": "attacker", "to_node": "internet",
         "outcome": "NOT_DETECTED", "reward": 1.0, "event_index": 1, "step": 1,
         "transition_allowed": True, "terminated": False, "terminal_reason": ""},
        {"event_type": "decision", "attempt": 2, "from_node": "internet", "to_node": "web_server",
         "outcome": "BLOCKED", "reward": -5.0, "event_index": 2, "step": 1,
         "transition_allowed": False, "terminated": True, "terminal_reason": "blocked"},
    ]


def test_empty_query_keeps_every_event():
    assert [e["event_index"] for e in search_events(_events(), "  ")] == [0, 1, 2]


def test_query_matches_node_names_and_attempt_numbers():
    events = _events()
    assert [e["event_index"] for e in search_events(events, "WEB")] == [2]
    assert [e["event_index"] for e in search_events(events, "attempt 2")] == [2]
    assert [e["event_index"] for e in search_events(events, "attacker")] == [0, 1]


def test_query_that_matches_nothing_returns_empty_list():
    assert search_events(_events(), "database") == []


def _timeline():
    if not source_options():
        pytest.skip("no recorded sources in this checkout")
    at = AppTest.from_file(str(ROOT / TIMELINE), default_timeout=300)
    at.session_state["platform_entered"] = True
    return at.run()


def _captions(at):
    return [c.value for c in at.caption]


def test_search_narrows_the_count_and_reset_restores_it():
    at = _timeline()
    assert not at.exception
    total = next(c for c in _captions(at) if "match the filters" in c)

    at.text_input(key="tl_search").set_value("zzz-no-such-text").run()
    assert not at.exception
    assert any(c.startswith("0 of ") for c in _captions(at))

    at.button(key="tl_reset").click().run()
    assert not at.exception
    assert at.session_state["tl_search"] == ""
    assert any(c == total for c in _captions(at))


def test_first_and_last_move_within_the_filtered_sequence():
    at = _timeline()
    at.button(key="tl_last").click().run()
    last = at.session_state["tl_event"]
    at.button(key="tl_first").click().run()
    first = at.session_state["tl_event"]

    assert not at.exception
    assert first <= last
    assert any(c.startswith("Event 1 of ") for c in _captions(at))


def test_selection_that_is_filtered_out_moves_to_a_valid_event():
    at = _timeline()
    at.button(key="tl_last").click().run()
    at.text_input(key="tl_search").set_value("attempt 1").run()

    assert not at.exception
    assert at.session_state["tl_event"] in at.session_state["tl_row_index"]
