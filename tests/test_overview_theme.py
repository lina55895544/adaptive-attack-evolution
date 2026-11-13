"""Overview data logic and theme palettes."""

from webui.overview import recent_activity, run_metrics, timeline_html
from webui.theme import badge, landing_hero, logo_svg, show_badge
from webui.tokens import DARK, LIGHT, chart_colors, palette


def _d(i, attempt, outcome, to="web_server", allowed=True):
    return {"event_type": "decision", "event_index": i, "attempt": attempt, "from_node": "internet",
            "to_node": to, "outcome": outcome, "transition_allowed": allowed, "reward": 1.0}


EVENTS = [
    _d(0, 1, "DETECTED"), _d(1, 1, "BLOCKED", allowed=False),
    {"event_type": "attempt_end", "attempt": 1, "reached_database": False},
    _d(2, 2, "NOT_DETECTED"), _d(3, 2, "NOT_DETECTED", to="database"),
    {"event_type": "attempt_end", "attempt": 2, "reached_database": True},
]


def test_metrics_separate_attempts_from_transitions():
    m = run_metrics(EVENTS)
    assert m == {"attempts": 2, "reached_database": 1, "detected_attempts": 1,
                 "blocked_attempts": 1, "transitions": 4}


def test_recent_activity_is_the_recorded_tail():
    rows = recent_activity(EVENTS, limit=2)
    assert [r["event"] for r in rows] == [3, 4]
    assert rows[-1]["label"] == "Database reached"
    assert "Database reached" in timeline_html(rows)
    assert recent_activity([]) == [] and timeline_html([]) == ""


def test_palettes_have_identical_keys_and_differ():
    assert set(DARK) == set(LIGHT)
    assert DARK["bg"] != LIGHT["bg"] and DARK["text"] != LIGHT["text"]
    assert palette("light") is LIGHT and palette("dark") is DARK
    assert chart_colors("light") != chart_colors("dark")


def test_landing_has_no_loop_diagram_and_logo_follows_theme():
    html = landing_hero()
    assert "aae-loop" not in html and "aae-hero-net" in html
    assert logo_svg("dark") != logo_svg("light")


def test_versioned_and_unknown_badges_do_not_raise(monkeypatch):
    rendered = []
    monkeypatch.setattr("webui.theme.st.markdown", lambda value, **kwargs: rendered.append(value))

    assert "VERSIONED EXPERIMENT RESULTS" in badge("VERSIONED EXPERIMENT RESULTS")
    show_badge("VERSIONED EXPERIMENT RESULTS")
    show_badge("FUTURE STATUS")

    assert len(rendered) == 2
    assert "FUTURE STATUS" in rendered[1]
