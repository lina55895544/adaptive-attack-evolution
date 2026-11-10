"""Graphical event timeline: a Streamlit custom component with a plain HTML/SVG front end.

The front end lives in ``webui/components/timeline/index.html``. It needs no build
step. Python sends the filtered events grouped by attempt; the browser sends back the
index of the marker that was clicked (or the arrow key pressed). Clicks become real
Streamlit component values, so the selected event lives in session state like every
other control.

Each marker's kind comes only from recorded fields: the event type, the defense
outcome, ``reached_database`` on an attempt end, and ``learning_update`` on a
decision. Nothing is estimated.
"""

from pathlib import Path

import streamlit.components.v1 as components

from src.timeline import describe
from webui.tokens import palette

_DIR = Path(__file__).parent / "components" / "timeline"
_component = components.declare_component("aae_timeline", path=str(_DIR))


def _kind(event):
    if event["event_type"] == "attempt_start":
        return "start"
    if event["event_type"] == "attempt_end":
        return "success" if event.get("reached_database") else "stop"
    outcome = event.get("outcome")
    if outcome == "BLOCKED":
        return "blocked"
    if outcome == "DETECTED":
        return "detected"
    return "move"


def _attempt_summaries(all_events):
    """Attempt-end facts for every attempt in the full run, whatever the filters are."""
    summaries = {}
    for event in all_events:
        if event["event_type"] == "attempt_end":
            summaries[event["attempt"]] = event
    return summaries


def _outcome_text(end):
    if end is None:
        return "outcome not recorded"
    if end.get("reached_database"):
        return "reached the database"
    reason = end.get("terminal_reason") or "stopped"
    return f"stopped at {end.get('final_node') or 'unknown'} ({reason})"


def build_lanes(all_events, visible_events):
    """Group the visible events by attempt. Summaries come from the full run."""
    summaries = _attempt_summaries(all_events)
    grouped = {}
    for event in visible_events:
        grouped.setdefault(event["attempt"], []).append(event)

    lanes = []
    for attempt in sorted(grouped):
        end = summaries.get(attempt)
        reward = end.get("total_reward") if end else None
        lanes.append({
            "attempt": attempt,
            "outcome": _outcome_text(end),
            "reward": round(float(reward), 2) if reward is not None else None,
            "events": [
                {
                    "i": event["event_index"],
                    "attempt": attempt,
                    "kind": _kind(event),
                    "learn": bool(event.get("event_type") == "decision" and event.get("learning_update")),
                    "title": describe(event),
                }
                for event in grouped[attempt]
            ],
        })
    return lanes


def timeline_graph(all_events, visible_events, selected, key, legend=True):
    """Render the graph. Returns ``{"index", "nonce"}`` for the latest click, or None."""
    return _component(
        lanes=build_lanes(all_events, visible_events),
        selected=selected,
        palette=palette(),
        legend=legend,
        key=key,
        default=None,
    )


def inspector_pairs(event):
    """Recorded fields of the selected event as (label, value) pairs.

    Missing values read "Not available". A value of zero is printed as zero.
    """
    def show(value):
        return "Not available" if value in (None, "") else str(value)

    if event["event_type"] == "attempt_end":
        return [
            ("Final node", show(event.get("final_node"))),
            ("Reached database", "yes" if event.get("reached_database") else "no"),
            ("Total reward", f"{event['total_reward']:+.2f}"),
            ("Terminal reason", show(event.get("terminal_reason"))),
            ("Steps", show(event.get("steps"))),
        ]
    if event["event_type"] == "attempt_start":
        return [("Starts at", show(event.get("node"))), ("Scenario", show(event.get("scenario")))]
    reward = event.get("reward")
    return [
        ("From", show(event.get("from_node"))),
        ("To", show(event.get("to_node"))),
        ("Defense outcome", show(event.get("outcome"))),
        ("Transition allowed", "yes" if event.get("transition_allowed") else "no"),
        ("Reward", f"{reward:+.1f}" if reward is not None else "Not available"),
        ("Sensor", show(event.get("sensor_id")) if event.get("sensor_id") else "none recorded for this source"),
        ("Q-learning update", "recorded" if event.get("learning_update") else "none for this event"),
        ("Ends the attempt", "yes" if event.get("terminated") else "no"),
        ("Terminal reason", show(event.get("terminal_reason"))),
        ("Available next nodes", ", ".join(event.get("available_actions") or []) or "Not available"),
    ]
