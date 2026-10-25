"""Network map generated from the real topology in ``src.network_model``.

The nodes and edges are read from ``build_network()`` and laid out in layers
(a node's layer is its shortest-path distance from the attacker). Sensors and
their probabilities come from ``src.scenarios``. Every node and edge state is
passed in by the caller, which derives it from recorded events.

The map is inline SVG. It is rendered with ``st.markdown(..., unsafe_allow_html=True)``
so that a live page can replace only the SVG element when an event arrives.
An iframe would reload on every update and flicker.
"""

import html

import networkx as nx

from src.network_model import build_network
from src.scenarios import get_scenario


WIDTH = 920
NODE_W = 138
NODE_H = 58
PAD_X = 84

KIND_ROLE = {
    "agent": "Simulated attacker",
    "network": "Entry network",
    "server": "Server",
    "target": "Target asset",
}

NODE_STATE_LABEL = {
    "not_visited": "Not visited",
    "current": "Current node",
    "visited": "Visited",
    "blocked_target": "Transition attempted and blocked",
    "reached": "Destination reached",
}

EDGE_STATE_LABEL = {
    "inactive": "Not used in this view",
    "previous": "Used by an earlier attempt",
    "traversed": "Traversed in this attempt",
    "blocked": "Attempted, blocked by defense",
    "selected": "Selected transition (current event)",
    "strategy": "Strategy change: the preferred route changed and was taken",
    "tie_break": "Random tie-break (no learned preference)",
}

MAP_CSS = """
.aae-map{background:var(--card);border:1px solid var(--border);border-radius:14px;padding:8px}
.aae-map-scroll{overflow-x:auto;padding-bottom:4px}
.aae-map svg{width:100%;height:auto;display:block}
@media (max-width:760px){.aae-map svg{min-width:640px}}
.aae-map .edge{fill:none;stroke:var(--border-strong);stroke-width:2;marker-end:url(#aae-arrow)}
.aae-map .edge.previous{stroke:var(--subtle);stroke-width:1.6;stroke-dasharray:3 5;opacity:.7}
.aae-map .edge.traversed{stroke:var(--secondary);stroke-width:3.2}
.aae-map .edge.blocked{stroke:var(--error);stroke-width:3;stroke-dasharray:6 5}
.aae-map .edge.strategy{stroke:var(--warning);stroke-width:4.2}
.aae-map .edge.tie_break{stroke:var(--muted);stroke-width:2.4;stroke-dasharray:2 4}
.aae-map .edge.selected{stroke-width:4.6}
.aae-map .edge.pulse{animation:aae-dash 1.2s linear infinite;stroke-dasharray:8 6}
@keyframes aae-dash{to{stroke-dashoffset:-28}}
.aae-map .node rect{fill:var(--input);stroke:var(--border);stroke-width:1.6;transition:stroke .3s ease,fill .3s ease}
.aae-map .node rect.inner{fill:none;stroke:var(--border);stroke-width:1}
.aae-map .node.shape-agent rect,.aae-map .node.shape-network rect{rx:29}
.aae-map .node.shape-server rect,.aae-map .node.shape-target rect{rx:12}
.aae-map .node.visited rect{stroke:var(--secondary);fill:var(--elevated)}
.aae-map .node.current rect{stroke:var(--secondary);stroke-width:2.8;fill:var(--secondary-soft)}
.aae-map .node.blocked_target rect{stroke:var(--error);stroke-width:2.4;fill:var(--error-soft)}
.aae-map .node.reached rect{stroke:var(--success);stroke-width:2.6;fill:var(--success-soft)}
.aae-map .node .label{fill:var(--text);font-size:13px;font-weight:600;text-anchor:middle}
.aae-map .node .role{fill:var(--muted);font-size:10px;text-anchor:middle}
.aae-map .node.not_visited .label{fill:var(--subtle)}
.aae-map .sensor path{fill:var(--border-strong)}
.aae-map .sensor text{fill:var(--muted);font-size:10.5px;font-weight:600}
.aae-map .sensor.alert path{fill:var(--success)}
.aae-map .sensor.alert text{fill:var(--success)}
.aae-map .tag{font-size:11px;font-weight:700;letter-spacing:.04em}
.aae-map .tag.strategy{fill:var(--warning)}
.aae-map .tag.blocked{fill:var(--error)}
.aae-map .tag.tie{fill:var(--muted)}
.aae-map .header{fill:var(--muted);font-size:12px}
.aae-map .header b{fill:var(--text)}
.aae-map .signal{fill:var(--secondary);}
.aae-map .glyph{fill:none;stroke:var(--muted);stroke-width:1.3;}
.aae-map .glyph-dot{fill:var(--primary);stroke:none;}
.aae-map .node.current{filter:url(#aae-glow);}
.aae-map .node.current .glyph,.aae-map .node.current .glyph-dot{stroke:var(--secondary);}
.aae-map .node.current .glyph-dot{fill:var(--secondary);}
.aae-legend{display:flex;flex-wrap:wrap;gap:.35rem 1.1rem;padding:.7rem .5rem .2rem;font-size:.78rem;color:var(--muted);}
.aae-legend span{display:inline-flex;align-items:center;gap:.4rem;}
.aae-legend i{display:inline-block;width:18px;height:3px;border-radius:2px;}
.aae-legend .lg-current{background:var(--secondary);}
.aae-legend .lg-blocked{background:var(--error);}
.aae-legend .lg-verified{background:var(--success);}
.aae-legend .lg-learning{background:var(--warning);}
.aae-legend .lg-inactive{background:var(--border-strong);}
.aae-legend .lg-signal{width:8px;height:8px;border-radius:50%;background:var(--secondary);}
@media (prefers-reduced-motion:reduce){.aae-map .edge.pulse{animation:none}.aae-map .signal{display:none}}
"""

MAP_LEGEND = (
    '<div class="aae-legend" aria-label="Map legend">'
    '<span><i class="lg-current"></i>Active path, selected transition</span>'
    '<span><i class="lg-blocked"></i>Blocked by the defense</span>'
    '<span><i class="lg-verified"></i>Verified: destination reached</span>'
    '<span><i class="lg-learning"></i>Strategy change (preferred route taken)</span>'
    '<span><i class="lg-inactive"></i>Not used in this view</span>'
    '<span><i class="lg-signal"></i>Moving dot: marks the selected transition</span>'
    "</div>"
)


def node_label(name):
    return name.replace("_", " ").capitalize()


def layout(graph=None):
    """Deterministic layered layout: x by distance from attacker, y by name order."""
    graph = graph or build_network()
    depth = nx.single_source_shortest_path_length(graph, "attacker")
    max_depth = max(depth.values())
    by_layer = {}
    for node in sorted(graph.nodes):
        by_layer.setdefault(depth[node], []).append(node)
    widest = max(len(nodes) for nodes in by_layer.values())
    height = max(340, 150 + widest * 120)

    positions = {}
    for layer, nodes in by_layer.items():
        x = PAD_X + layer * (WIDTH - 2 * PAD_X) / max(1, max_depth)
        span = (len(nodes) - 1) * 120
        for i, node in enumerate(nodes):
            y = height / 2 + (i * 120 - span / 2)
            positions[node] = (round(x, 1), round(y, 1))
    return positions, height, depth


def _edge_path(p1, p2):
    x1, y1 = p1
    x2, y2 = p2
    sx = x1 + NODE_W / 2
    tx = x2 - NODE_W / 2
    if abs(y1 - y2) < 1:
        return f"M{sx:.1f} {y1:.1f} L{tx:.1f} {y2:.1f}"
    mid = (sx + tx) / 2
    return f"M{sx:.1f} {y1:.1f} C{mid:.1f} {y1:.1f} {mid:.1f} {y2:.1f} {tx:.1f} {y2:.1f}"


def sensor_probabilities(scenario_name):
    """Configured probabilities of a scenario, keyed by sensor name."""
    if not scenario_name:
        return {}
    scenario = get_scenario(scenario_name)
    return {
        name: {
            "detect_prob": profile.detect_prob,
            "block_prob": profile.block_prob,
            "blocked_prob": profile.detect_prob * profile.block_prob,
        }
        for name, profile in scenario.sensors.items()
    }


def node_states(route_nodes, blocked_at, reached_database, current=None):
    """State of each node for one view, derived only from recorded events.

    * visited: on the route shown so far
    * current: the node where the selected event happens
    * blocked_target: the node a BLOCKED transition was attempted into
    * reached: the database, when the attempt arrived there
    """
    states = {node: "visited" for node in route_nodes}
    if current in states:
        states[current] = "current"
    if blocked_at:
        states[blocked_at] = "blocked_target"
    if reached_database and "database" in states:
        states["database"] = "reached"
    return states


def _glyph(kind, cx, cy):
    """Small geometric symbol for a node's role. Drawn with strokes, no fills."""
    if kind == "agent":
        return (f'<circle class="glyph" cx="{cx}" cy="{cy}" r="6"/>'
                f'<circle class="glyph-dot" cx="{cx}" cy="{cy}" r="2.2"/>')
    if kind == "network":
        return (f'<circle class="glyph" cx="{cx}" cy="{cy}" r="6"/>'
                f'<path class="glyph" d="M{cx - 6} {cy} H{cx + 6} M{cx} {cy - 6} Q{cx + 3} {cy} {cx} {cy + 6} Q{cx - 3} {cy} {cx} {cy - 6}"/>')
    if kind == "target":
        return (f'<ellipse class="glyph" cx="{cx}" cy="{cy - 3.5}" rx="5.5" ry="2"/>'
                f'<path class="glyph" d="M{cx - 5.5} {cy - 3.5} V{cy + 3.5} A5.5 2 0 0 0 {cx + 5.5} {cy + 3.5} V{cy - 3.5}"/>')
    return (f'<rect class="glyph" x="{cx - 6}" y="{cy - 6}" width="12" height="5" rx="1.5"/>'
            f'<rect class="glyph" x="{cx - 6}" y="{cy + 1}" width="12" height="5" rx="1.5"/>')


def render_map(
    scenario=None,
    route=None,
    blocked_at=None,
    selected_edge=None,
    strategy_edge=None,
    tie_edge=None,
    previous_routes=(),
    observed=None,
    current=None,
    reached_database=False,
    alerts=(),
    header=None,
    selected_kind=None,
):
    """Return the map as an HTML fragment (a div containing inline SVG).

    ``route``: nodes visited in the displayed attempt, in order (from events).
    ``blocked_at``: node a BLOCKED transition went into, if any.
    ``selected_edge``: (from, to) of the event currently selected.
    ``strategy_edge``: (from, to) of a recorded preferred-action change being taken.
    ``tie_edge``: (from, to) of a random tie-break choice (not a learned change).
    ``previous_routes``: node lists of earlier attempts, drawn faintly.
    ``observed``: {node: {"attempts", "blocked", "detected"}} from the events shown.
    ``alerts``: sensor node names with a recorded DETECTED or BLOCKED event.
    ``header``: optional (attempt, event position, total) text for the top bar.
    ``selected_kind``: outcome of the selected event, used for its edge colour.
    """
    graph = build_network()
    positions, height, _ = layout(graph)
    route = list(route or [])
    route_edges = set(zip(route, route[1:]))

    previous_edges = set()
    for path in previous_routes:
        previous_edges.update(zip(path, path[1:]))

    node_st = node_states(route, blocked_at, reached_database, current)

    edge_svg = []
    edge_tags = []
    signal_svg = []
    for source, target in graph.edges:
        classes = ["edge"]
        state = "inactive"
        if (source, target) in previous_edges:
            state = "previous"
        if (source, target) in route_edges:
            state = "traversed"
        if blocked_at and route and (route[-1], blocked_at) == (source, target):
            state = "blocked"
        if tie_edge and tuple(tie_edge) == (source, target):
            state = "tie_break"
        if strategy_edge and tuple(strategy_edge) == (source, target):
            state = "strategy"
        is_selected = bool(selected_edge and tuple(selected_edge) == (source, target))
        if is_selected:
            classes.append("selected")
            if selected_kind != "BLOCKED":
                classes.append("pulse")
        classes.append(state)
        d = _edge_path(positions[source], positions[target])
        edge_id = f"e-{source}-{target}"
        edge_svg.append(
            f'<path class="{" ".join(classes)}" id="{edge_id}" data-from="{source}" data-to="{target}" d="{d}"/>'
        )
        if is_selected and selected_kind != "BLOCKED":
            # A signal dot travels along the selected edge. It marks the real selected
            # transition; it is hidden when reduced motion is requested.
            signal_svg.append(
                f'<circle class="signal" r="5"><animateMotion dur="1.8s" repeatCount="indefinite">'
                f'<mpath href="#{edge_id}"/></animateMotion></circle>'
            )
        if state == "strategy":
            (x1, y1), (x2, y2) = positions[source], positions[target]
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2 - 10
            edge_tags.append(f'<text class="tag strategy" x="{mx:.0f}" y="{my:.0f}" text-anchor="middle">STRATEGY CHANGE</text>')
        elif state == "tie_break":
            (x1, y1), (x2, y2) = positions[source], positions[target]
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2 - 10
            edge_tags.append(f'<text class="tag tie" x="{mx:.0f}" y="{my:.0f}" text-anchor="middle">TIE-BREAK</text>')
        if state == "blocked":
            (x1, y1), (x2, y2) = positions[source], positions[target]
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2 - 10
            edge_tags.append(f'<text class="tag blocked" x="{mx:.0f}" y="{my:.0f}" text-anchor="middle">BLOCKED</text>')

    node_svg = []
    for name in sorted(graph.nodes):
        x, y = positions[name]
        attrs = graph.nodes[name]
        kind = attrs.get("kind", "server")
        sensor = attrs.get("sensor")
        state = node_st.get(name, "not_visited")
        sensor_svg = ""
        if sensor:
            alert = name in alerts
            sensor_class = "sensor alert" if alert else "sensor"
            sensor_svg = (
                f'<g class="{sensor_class}"><path d="M{x} {y - NODE_H / 2 - 22} l9 9 -9 9 -9 -9z"/>'
                f'<text x="{x + 14}" y="{y - NODE_H / 2 - 13}">{html.escape(sensor)}</text></g>'
            )
        role = "Guarded server" if sensor else KIND_ROLE.get(kind, "Node")
        inner = (
            f'<rect class="inner" x="{x - NODE_W / 2 + 4}" y="{y - NODE_H / 2 + 4}" '
            f'width="{NODE_W - 8}" height="{NODE_H - 8}"/>'
            if kind == "target" else ""
        )
        node_svg.append(
            sensor_svg
            + f'<g class="node {state} shape-{kind}" data-node="{name}" '
            + f'aria-label="{html.escape(node_label(name))}: {html.escape(NODE_STATE_LABEL.get(state, state))}">'
            + f'<rect x="{x - NODE_W / 2}" y="{y - NODE_H / 2}" width="{NODE_W}" height="{NODE_H}"/>'
            + inner
            + _glyph(kind, x - NODE_W / 2 + 18, y - NODE_H / 2 + 15)
            + f'<text class="label" x="{x}" y="{y - 2}">{html.escape(node_label(name))}</text>'
            + f'<text class="role" x="{x}" y="{y + 14}">{html.escape(role)}</text></g>'
        )

    header_svg = ""
    if header:
        attempt, position, total = header
        header_svg = (
            f'<text class="header" x="14" y="22">Attempt <tspan font-weight="700" style="fill:var(--text)">'
            f"{attempt}</tspan></text>"
            f'<text class="header" x="{WIDTH - 14}" y="22" text-anchor="end">Event '
            f'<tspan font-weight="700" style="fill:var(--text)">{position}</tspan> of {total}</text>'
        )

    return (
        '<div class="aae-map"><div class="aae-map-scroll">'
        f'<svg viewBox="0 0 {WIDTH} {int(height)}" role="img" '
        'aria-label="Network map generated from the network model">'
        '<defs><pattern id="aae-grid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" style="stroke:var(--grid)" stroke-width="1"/></pattern><filter id="aae-glow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter><marker id="aae-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
        'markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" style="fill:var(--subtle)"/></marker></defs>'
        f'<rect width="100%" height="100%" fill="url(#aae-grid)"/>'
        f"{header_svg}{''.join(edge_svg)}{''.join(edge_tags)}{''.join(node_svg)}{''.join(signal_svg)}"
        "</svg></div>" + MAP_LEGEND + "</div>"
    )


def render_node_details(node, scenario=None, observed=None, state=None):
    """Text panel for one node, built from the model and the events shown."""
    graph = build_network()
    attrs = graph.nodes[node]
    lines = [f"**{node_label(node)}** · {KIND_ROLE.get(attrs.get('kind'), 'Node')}"]
    if state:
        lines.append(f"State in this view: {NODE_STATE_LABEL.get(state, state)}")
    successors = sorted(graph.successors(node))
    lines.append("Connects to: " + (", ".join(successors) if successors else "nothing (terminal)"))
    sensor = attrs.get("sensor")
    if sensor:
        probs = sensor_probabilities(scenario).get(sensor)
        if probs:
            lines.append(
                f"{sensor} (configured, {scenario}): P(detected) = {probs['detect_prob']}, "
                f"P(blocked | detected) = {probs['block_prob']}, P(blocked) = {probs['blocked_prob']:.3f}"
            )
    else:
        lines.append("No sensor here: transitions into this node are always NOT_DETECTED.")
    if observed:
        lines.append(
            f"Observed in the events shown: {observed['attempts']} transitions into this node, "
            f"{observed['detected']} detected, {observed['blocked']} blocked."
        )
    return "\n\n".join(lines)
