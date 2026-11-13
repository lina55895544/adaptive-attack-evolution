"""Shared compact attack replay controls and map projection.

The map and event strip consume the same recorded event sequence. The strip
projects decision phases into one chronological item while preserving the raw
event index used by the event inspector and map.
"""

import streamlit as st

from src.timeline import decision_events
from webui.network_map import render_map
from webui.runs import map_view
from webui.network_replay import render_network_replay


def compact_attempt_events(events, attempt):
    rows = [event for event in events if event.get("attempt") == attempt]
    projected = decision_events(rows)
    items = [event for event in rows if event.get("event_type") == "attempt_start"]
    resolved_ids = {event.get("decision_id") for event in projected}
    for event in rows:
        if event.get("event_type") == "decision_made" and event.get("decision_id") not in resolved_ids:
            pending = dict(event)
            pending["strip_kind"] = "attempted"
            items.append(pending)
    for decision in projected:
        related = [event for event in rows
                   if event.get("decision_id") == decision.get("decision_id")]
        # Point to the latest recorded phase so the map can show the actual
        # defense result and learning record when those phases are available.
        event = max(related, key=lambda row: row.get("event_index", 0)) if related else decision
        item = dict(decision)
        item["event_index"] = event.get("event_index", decision.get("event_index", 0))
        item["strip_kind"] = (
            "blocked" if decision.get("outcome") == "BLOCKED" else
            "detected_moved" if decision.get("detected") and decision.get("transition_allowed") else
            "detected" if decision.get("detected") else
            "learned" if decision.get("learning_update") else
            "moved" if decision.get("transition_allowed") else "attempted"
        )
        items.append(item)
    items.extend(event for event in rows if event.get("event_type") == "attempt_end")
    return sorted(items, key=lambda event: event.get("event_index", 0))


def render_event_strip(events, attempt, selected_index, key_prefix, *, columns=3,
                       in_progress=False):
    """Render one compact, wrapping event strip; return the selected raw index."""
    items = compact_attempt_events(events, attempt)
    if not items:
        st.caption("No events recorded for this attempt yet.")
        return selected_index
    if not any(event.get("event_type") == "attempt_end" for event in items):
        message = ("Attempt in progress · terminal outcome has not been recorded yet."
                   if in_progress else
                   "Incomplete recording · outcome unavailable; the attempt has no recorded terminal event.")
        st.caption(message)
    labels = {
        "attempt_start": "Start",
        "blocked": "Blocked",
        "detected": "Detected · moved",
        "detected_moved": "Detected · moved",
        "learned": "Move",
        "moved": "Move",
        "attempted": "Move pending",
        "attempt_end": "Database reached" if any(
            row.get("event_type") == "attempt_end" and row.get("reached_database")
            for row in items
        ) else "Stopped",
    }
    st.markdown("**Attempt events**")
    for offset in range(0, len(items), columns):
        batch = items[offset:offset + columns]
        cells = st.columns(columns)
        for cell, event in zip(cells, batch):
            index = event.get("event_index", 0)
            kind = event.get("strip_kind", event.get("event_type"))
            label = labels.get(kind, "Event")
            if event.get("learning_update"):
                label += " · Q updated"
            edge = ""
            if event.get("from_node") and event.get("to_node"):
                edge = f"\n{event['from_node'].replace('_', ' ')} → {event['to_node'].replace('_', ' ')}"
            title = f"{label}{edge}"
            if cell.button(title, key=f"{key_prefix}-{attempt}-{index}",
                           type="primary" if index == selected_index else "secondary",
                           width="stretch"):
                selected_index = index
    return selected_index


def render_replay_map(events, attempt, event_index, scenario, topology_id,
                      config=None, changes=None):
    """Render the shared event-derived network map used by both replay pages."""
    config = config or {}
    view = map_view(events, attempt, event_index, scenario=scenario, changes=changes)
    indices = sorted(
        event.get("event_index", event.get("sequence_number", 0))
        for event in events if event.get("attempt") == attempt
    )
    position = max(1, sum(index <= event_index for index in indices))
    total = max(1, len(indices))
    focus_key = f"replay-{scenario}-{attempt}-focus"
    markup = render_map(
        scenario=scenario,
        route=view["route"],
        blocked_at=view["blocked_at"],
        selected_edge=view["selected_edge"],
        strategy_edge=view["strategy_edge"],
        tie_edge=view["tie_edge"],
        planned_route=view.get("planned_route"),
        previous_routes=view["previous_routes"],
        observed=view["observed"],
        current=view["current"],
        reached_database=view["reached_database"],
        alerts=view["alerts"],
        header=(attempt, position, total),
        selected_kind=view["selected_kind"],
        topology_id=topology_id,
        sensor_c_enabled=config.get("sensor_c_enabled"),
        focus_node=st.session_state.get(focus_key),
    )
    interaction = render_network_replay(
        markup, events, attempt, event_index, key=f"network-{scenario}-{attempt}-{topology_id}",
    )
    if isinstance(interaction, dict) and interaction.get("node"):
        st.session_state[focus_key] = interaction["node"]
    return view, interaction
