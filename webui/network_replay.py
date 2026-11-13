"""Clickable recorded network map for the synchronized replay workspace."""

from pathlib import Path

import streamlit.components.v1 as components

from webui.network_map import MAP_CSS
from webui.tokens import palette

_DIR = Path(__file__).parent / "components" / "network"
_component = components.declare_component("aae_network_replay", path=str(_DIR))


def event_candidates(events, attempt):
    """Index recorded decisions by the real nodes and directed edges they mention."""
    rows = []
    for event in events:
        if event.get("attempt") != attempt:
            continue
        if event.get("event_type") not in ("decision", "decision_made"):
            continue
        if not event.get("from_node") or not event.get("to_node"):
            continue
        rows.append({
            "index": event.get("event_index", event.get("sequence_number", 0)),
            "from": event["from_node"], "to": event["to_node"],
        })
    return sorted(rows, key=lambda row: row["index"])


def render_network_replay(markup, events, attempt, selected, key):
    """Render the server-computed topology and return a clicked event selection."""
    colors = palette()
    variables = ";".join(
        f"--{name}:{value}" for name, value in colors.items()
    ) + ";" + ";".join(
        f"--{name.replace('_', '-')}: {value}" for name, value in colors.items()
    )
    return _component(
        markup=markup,
        css=MAP_CSS,
        variables=variables,
        events=event_candidates(events, attempt),
        selected=selected,
        attempt=attempt,
        key=key,
        default=None,
    )
