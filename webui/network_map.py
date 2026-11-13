"""Circular, event-driven network map for the existing Streamlit views.

Node and directed-edge data always come from ``src.network_model``. The
coordinates below only place those real graph entities on the canvas; they do
not create or imply simulation transitions. Attempt state is derived from the
recorded event prefix supplied by ``webui.runs.map_view``.
"""

import html
import math

import networkx as nx

from src.network_model import TOPOLOGY_V3_FAMILY, build_network
from src.scenarios import get_scenario


WIDTH_V1 = 1010
WIDTH_V2 = 1210
WIDTH_V3 = 1280
HEIGHT_V1 = 520
HEIGHT_V2 = 550
HEIGHT_V3 = 660
NODE_R = 31
LABEL_OFFSETS = {
    "attacker": (0, 52), "internet": (0, -47),
    "web_server": (0, 50), "mail_server": (0, 50),
    "authentication_server": (0, 51), "application_server": (0, 51),
    "internal_server": (0, 50), "file_server": (0, 50),
    "server_b": (0, 50), "database": (0, 52),
}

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
.aae-map{background:var(--bg_2);border:1px solid var(--border);border-radius:16px;padding:8px;overflow:hidden}
.aae-map-scroll{overflow:hidden;padding:0 0 4px}
.aae-map svg{width:100%;height:auto;display:block}
.aae-map .edge{fill:none;stroke:var(--border-strong);stroke-width:1.35;stroke-linecap:round;marker-end:url(#aae-arrow)}
.aae-map .edge.previous{stroke:var(--subtle);stroke-width:1.2;stroke-dasharray:2 7;opacity:.42}
.aae-map .edge.traversed{stroke:var(--secondary);stroke-width:2.5;stroke-dasharray:7 6;opacity:.94;marker-end:url(#aae-arrow-cyan)}
.aae-map .edge.blocked{stroke:var(--error);stroke-width:2.8;stroke-dasharray:5 5;marker-end:url(#aae-arrow-red)}
.aae-map .edge.strategy{stroke:var(--warning);stroke-width:2.8;stroke-dasharray:9 6;marker-end:url(#aae-arrow-yellow)}
.aae-map .edge.replanned:not(.blocked){stroke:var(--secondary);stroke-width:2.8;stroke-dasharray:3 4;marker-end:url(#aae-arrow-cyan);opacity:1}
.aae-map .edge.strategy.blocked{stroke:var(--error);marker-end:url(#aae-arrow-red)}
.aae-map .edge.tie_break{stroke:var(--muted);stroke-width:2;stroke-dasharray:2 5}
.aae-map .edge.selected{stroke-width:3.4;stroke-dasharray:7 6}
.aae-map .edge:focus-visible{stroke-width:4;filter:url(#aae-glow);outline:none}
.aae-map .edge.selected:not(.blocked):not(.strategy){stroke:var(--secondary);marker-end:url(#aae-arrow-cyan)}
.aae-map .edge.exposure-used{stroke:var(--secondary);stroke-width:var(--edge-width,2.2px);opacity:.76}
.aae-map .edge.exposure-detected{stroke:var(--warning);stroke-width:var(--edge-width,2.4px);opacity:.86}
.aae-map .edge.exposure-blocked{stroke:var(--error);stroke-width:var(--edge-width,2.8px);opacity:.94}
.aae-map .edge.exposure-reached:not(.exposure-blocked):not(.exposure-detected){stroke:var(--success);stroke-width:var(--edge-width,2.5px);opacity:.9}
.aae-map .node.focused .state-ring{stroke:var(--violet);stroke-width:3;opacity:1;stroke-dasharray:3 3}
.aae-map .edge.pending{opacity:1;animation:aae-dash 1s linear infinite}
.aae-map .edge.pulse{animation:aae-dash 1s linear infinite}
@keyframes aae-dash{to{stroke-dashoffset:-26}}
.aae-map .node .body{fill:var(--input);stroke:var(--border-strong);stroke-width:1.5;transition:stroke .25s ease,fill .25s ease}
.aae-map .node:focus-visible .body{stroke:var(--text);stroke-width:3;outline:none}
.aae-map .node .state-ring{fill:none;stroke:transparent;stroke-width:2.2;opacity:0;transition:opacity .25s ease}
.aae-map .node.visited .state-ring{stroke:var(--success);opacity:.78}
.aae-map .node.visited .body{fill:var(--elevated);stroke:var(--success);stroke-width:1.7}
.aae-map .node.current{filter:url(#aae-glow)}
.aae-map .node.current .state-ring{stroke:var(--secondary);stroke-width:3;opacity:1}
.aae-map .node.current .body{stroke:var(--secondary);stroke-width:2.4;fill:var(--secondary-soft)}
.aae-map .node.blocked_target .state-ring{stroke:var(--warning);stroke-width:2.8;opacity:1}
.aae-map .node.blocked_target .body{fill:var(--warning-soft);stroke:var(--warning);stroke-width:2.4}
.aae-map .node.blocked_target.visited .state-ring{stroke:var(--success);stroke-dasharray:3 3}
.aae-map .node.reached{filter:url(#aae-glow-green)}
.aae-map .node.reached .state-ring{stroke:var(--success);stroke-width:3.2;opacity:1}
.aae-map .node.reached .body{fill:var(--success-soft);stroke:var(--success);stroke-width:2.6}
.aae-map .node.shape-agent .body{fill:var(--primary);stroke:var(--primary-hover);stroke-width:2.2}
.aae-map .node.shape-agent .agent-glyph{fill:var(--bg_2);stroke:none}
.aae-map .node.shape-network .body{fill:var(--violet-soft);stroke:var(--violet);stroke-width:1.8}
.aae-map .node.shape-target .body{stroke:var(--primary);stroke-width:2}
.aae-map .node.shape-target .target-ring{fill:none;stroke:var(--primary);stroke-width:1.2;opacity:.65}
.aae-map .node.current.shape-agent .body{fill:var(--secondary-soft);stroke:var(--secondary)}
.aae-map .node .node-glyph{fill:none;stroke:var(--muted);stroke-width:1.3;stroke-linecap:round;stroke-linejoin:round}
.aae-map .node.current .node-glyph{stroke:var(--secondary)}
.aae-map .node.blocked_target .node-glyph{stroke:var(--warning)}
.aae-map .node .label{fill:var(--text);font-size:12px;font-weight:650;text-anchor:middle;paint-order:stroke;stroke:var(--bg_2);stroke-width:3px;stroke-linejoin:round}
.aae-map .node .visit-count{fill:var(--secondary);font-size:9px;font-weight:750;text-anchor:middle}
.aae-map .node.not_visited .label{fill:var(--muted)}
.aae-map .sensor .sensor-badge{fill:var(--bg_2);stroke:var(--violet);stroke-width:1.5}
.aae-map .sensor text{fill:var(--muted);font-size:9px;font-weight:700}
.aae-map .sensor.alert .sensor-badge{stroke:var(--success);fill:var(--success-soft)}
.aae-map .sensor.alert text{fill:var(--success)}
.aae-map .sensor.disabled .sensor-badge{stroke:var(--border-strong);stroke-dasharray:2 2;opacity:.65}
.aae-map .sensor.disabled text{fill:var(--subtle)}
.aae-map .blocked-marker{fill:var(--warning);stroke:var(--bg_2);stroke-width:2}
.aae-map .blocked-x{stroke:var(--bg_2);stroke-width:2.5;stroke-linecap:round}
.aae-map .tag{font-size:10px;font-weight:750;letter-spacing:.04em;paint-order:stroke;stroke:var(--bg_2);stroke-width:4px;stroke-linejoin:round}
.aae-map .tag.strategy{fill:var(--warning)}
.aae-map .tag.blocked{fill:var(--error)}
.aae-map .tag.tie{fill:var(--muted)}
.aae-map .tag.replan{fill:var(--secondary)}
.aae-map .header{fill:var(--muted);font-size:11px}
.aae-map .signal{fill:var(--secondary);filter:url(#aae-glow)}
.aae-legend{display:flex;flex-wrap:wrap;gap:.35rem 1rem;padding:.7rem .4rem .15rem;font-size:.75rem;color:var(--muted)}
.aae-legend span{display:inline-flex;align-items:center;gap:.4rem}
.aae-legend i{display:inline-block;width:20px;height:2px;border-radius:2px}
.aae-legend .lg-current{background:var(--secondary)}
.aae-legend .lg-blocked{background:var(--error)}
.aae-legend .lg-verified{background:var(--success)}
.aae-legend .lg-learning{background:var(--warning)}
.aae-legend .lg-coverage{background:linear-gradient(90deg,var(--secondary),var(--warning),var(--error),var(--success))}
.aae-legend .lg-tie{background-image:linear-gradient(90deg,var(--muted) 50%,transparent 50%);background-size:4px 2px}
.aae-legend .lg-inactive{background:var(--border-strong)}
.aae-legend .lg-signal{width:8px;height:8px;border-radius:50%;background:var(--violet)}
@media (prefers-reduced-motion:reduce){.aae-map .edge.pending,.aae-map .edge.pulse{animation:none}.aae-map .signal{display:none}}
"""

MAP_LEGEND = (
    '<div class="aae-legend" aria-label="Map legend">'
    '<span><i class="lg-current"></i>Active / selected path</span>'
    '<span><i class="lg-blocked"></i>Blocked by the defense</span>'
    '<span><i class="lg-verified"></i>Entered / target reached</span>'
    '<span><i class="lg-learning"></i>Recorded preferred-action change</span>'
    '<span><i class="lg-coverage"></i>Experiment coverage: width = attempts; color = result</span>'
    '<span><i class="lg-tie"></i>Tie-break (not learned)</span>'
    '<span><i class="lg-inactive"></i>Other legal topology edges</span>'
    '<span><i class="lg-signal"></i>Sensor marker</span>'
    "</div>"
)


def node_label(name):
    return name.replace("_", " ").capitalize()


def layout(graph=None):
    """Stable, spatial layouts for the versioned graphs used by the engine."""
    graph = graph or build_network()
    depth = nx.single_source_shortest_path_length(graph, "attacker")
    topology_id = graph.graph.get("topology_id", "aae_v1")
    if topology_id == "aae_v2":
        positions = {
            "attacker": (90, 280), "internet": (255, 170),
            "web_server": (430, 95), "mail_server": (430, 435),
            "authentication_server": (610, 265), "application_server": (790, 340),
            "internal_server": (975, 80), "file_server": (975, 430),
            "database": (1140, 265),
        }
        graph.graph["layout_width"] = WIDTH_V2
        return positions, HEIGHT_V2, depth

    if topology_id in TOPOLOGY_V3_FAMILY:
        # Spatial layout for the expanded graph. Coordinates do not add edges.
        positions = {
            "attacker": (100, 330), "internet": (285, 190),
            "web_server": (485, 115), "mail_server": (485, 545),
            "authentication_server": (700, 315), "application_server": (900, 230),
            "internal_server": (1000, 470), "file_server": (755, 555),
            "database": (1165, 330),
        }
        graph.graph["layout_width"] = WIDTH_V3
        return positions, HEIGHT_V3, depth

    positions = {
        "attacker": (95, 260), "internet": (270, 155),
        "web_server": (465, 260), "internal_server": (665, 125),
        "server_b": (665, 395), "database": (900, 260),
    }
    graph.graph["layout_width"] = WIDTH_V1
    return positions, HEIGHT_V1, depth


def _edge_path(p1, p2, reciprocal=False):
    x1, y1 = p1
    x2, y2 = p2
    dx, dy = x2 - x1, y2 - y1
    distance = max(1.0, (dx * dx + dy * dy) ** 0.5)
    ux, uy = dx / distance, dy / distance
    sx, sy = x1 + ux * NODE_R, y1 + uy * NODE_R
    tx, ty = x2 - ux * (NODE_R + 7), y2 - uy * (NODE_R + 7)
    if reciprocal:
        cx, cy = (x1 + x2) / 2 - uy * 25, (y1 + y2) / 2 + ux * 25
        return f"M{sx:.1f} {sy:.1f} Q{cx:.1f} {cy:.1f} {tx:.1f} {ty:.1f}"
    return f"M{sx:.1f} {sy:.1f} L{tx:.1f} {ty:.1f}"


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
        states[blocked_at] = (
            "blocked_target visited" if blocked_at in route_nodes else "blocked_target"
        )
    if reached_database and "database" in states:
        states["database"] = "reached"
    return states


def _glyph(kind, cx, cy):
    """Small circular/line glyphs that stay legible inside each node."""
    if kind == "agent":
        return (f'<circle class="agent-glyph" cx="{cx}" cy="{cy - 3}" r="3.2"/>'
                f'<path class="node-glyph" d="M{cx - 6} {cy + 7} Q{cx - 5} {cy + 1} {cx} {cy + 1} '
                f'Q{cx + 5} {cy + 1} {cx + 6} {cy + 7} Z"/>')
    if kind == "network":
        return (f'<circle class="node-glyph" cx="{cx}" cy="{cy}" r="8"/>'
                f'<path class="node-glyph" d="M{cx - 8} {cy} H{cx + 8} '
                f'M{cx} {cy - 8} C{cx - 4} {cy - 4} {cx - 4} {cy + 4} {cx} {cy + 8} '
                f'C{cx + 4} {cy + 4} {cx + 4} {cy - 4} {cx} {cy - 8}"/>')
    if kind == "target":
        return (f'<circle class="node-glyph" cx="{cx}" cy="{cy}" r="8"/>'
                f'<circle class="node-glyph" cx="{cx}" cy="{cy}" r="3"/>')
    return (f'<circle class="node-glyph" cx="{cx - 6}" cy="{cy}" r="2.4"/>'
            f'<circle class="node-glyph" cx="{cx}" cy="{cy}" r="2.4"/>'
            f'<circle class="node-glyph" cx="{cx + 6}" cy="{cy}" r="2.4"/>')


def render_map(
    scenario=None,
    route=None,
    blocked_at=None,
    selected_edge=None,
    strategy_edge=None,
    tie_edge=None,
    planned_route=None,
    previous_routes=(),
    observed=None,
    current=None,
    reached_database=False,
    alerts=(),
    header=None,
    selected_kind=None,
    topology_id="aae_v1",
    sensor_c_enabled=None,
    edge_metrics=None,
    focus_node=None,
):
    """Return the map as an HTML fragment (a div containing inline SVG).

    ``route``: nodes visited in the displayed attempt, in order (from events).
    ``blocked_at``: node a BLOCKED transition went into, if any.
    ``selected_edge``: (from, to) of the event currently selected.
    ``strategy_edge``: (from, to) of a recorded preferred-action change being taken.
    ``tie_edge``: (from, to) of a random tie-break choice (not a learned change).
    ``planned_route``: the recorded continuation selected by a replan event.
    ``previous_routes``: node lists of earlier attempts, drawn faintly.
    ``observed``: {node: {"attempts", "blocked", "detected"}} from the events shown.
    ``alerts``: sensor node names with a recorded DETECTED or BLOCKED event.
    ``header``: optional (attempt, event position, total) text for the top bar.
    ``selected_kind``: outcome of the selected event, used for its edge colour.
    """
    graph = build_network(topology_id)
    positions, height, _ = layout(graph)
    width = graph.graph.get("layout_width", WIDTH_V1)
    route = list(route or [])
    route_edges = set(zip(route, route[1:]))
    planned_route = list(planned_route or [])
    planned_edges = set(zip(planned_route, planned_route[1:]))
    planned_first_edge = next(iter(zip(planned_route, planned_route[1:])), None)

    previous_edges = set()
    for path in previous_routes:
        previous_edges.update(zip(path, path[1:]))

    node_st = node_states(route, blocked_at, reached_database, current)
    edge_metrics = edge_metrics or {}
    visit_counts = {name: route.count(name) for name in set(route)}

    edge_svg, edge_tags, signal_svg = [], [], []
    for source, target in graph.edges:
        edge = (source, target)
        is_blocked = bool(blocked_at and route and (route[-1], blocked_at) == edge)
        is_strategy = bool(strategy_edge and tuple(strategy_edge) == edge)
        is_tie = bool(tie_edge and tuple(tie_edge) == edge)
        is_selected = bool(selected_edge and tuple(selected_edge) == edge)
        is_replanned = edge in planned_edges
        if is_blocked:
            state = "blocked"
        elif is_strategy:
            state = "strategy"
        elif is_tie:
            state = "tie_break"
        elif edge in route_edges:
            state = "traversed"
        elif edge in previous_edges:
            state = "previous"
        else:
            state = "inactive"

        classes = ["edge", state]
        counts = edge_metrics.get(edge, {})
        if counts.get("attempts", 0):
            classes.append("exposure-used")
        if counts.get("detected", 0):
            classes.append("exposure-detected")
        if counts.get("blocked", 0):
            classes.append("exposure-blocked")
        if counts.get("reached_database", 0):
            classes.append("exposure-reached")
        if is_blocked and is_strategy:
            classes.append("strategy")
        if is_selected:
            classes.append("selected")
            if selected_kind == "PENDING":
                classes.append("pending")
            elif selected_kind != "BLOCKED":
                classes.append("pulse")
        if is_replanned:
            classes.append("replanned")
        d = _edge_path(
            positions[source], positions[target], reciprocal=graph.has_edge(target, source)
        )
        edge_width = min(5.8, 1.35 + 0.72 * math.log2(1 + counts.get("attempts", 0)))
        if counts.get("blocked", 0):
            edge_width = min(6.0, 2.0 + 0.72 * math.log2(1 + counts["blocked"]))
        elif counts.get("detected", 0):
            edge_width = min(5.6, 1.8 + 0.72 * math.log2(1 + counts["detected"]))
        elif counts.get("reached_database", 0):
            edge_width = min(5.6, 1.8 + 0.72 * math.log2(1 + counts["reached_database"]))
        edge_id = f"e-{source}-{target}"
        edge_svg.append(
            f'<path class="{" ".join(classes)}" id="{edge_id}" data-from="{source}" '
            f'data-to="{target}" tabindex="0" role="button" aria-label="Inspect modeled transition: '
            f'{html.escape(node_label(source))} to {html.escape(node_label(target))}" d="{d}" '
            f'style="--edge-width:{edge_width:.1f}px"><title>{html.escape(node_label(source))} → '
            f'{html.escape(node_label(target))} · observed {counts.get("attempts", 0)} · '
            f'entered {counts.get("entered", 0)} · blocked {counts.get("blocked", 0)} · '
            f'detected {counts.get("detected", 0)} · on database-reaching attempts '
            f'{counts.get("reached_database", 0)}'
            f'{" · selected replanned continuation" if is_replanned else ""}</title></path>'
        )
        if is_selected and selected_kind != "BLOCKED":
            signal_svg.append(
                f'<circle class="signal" r="4"><animateMotion dur="1.6s" repeatCount="indefinite">'
                f'<mpath href="#{edge_id}"/></animateMotion></circle>'
            )

        x1, y1 = positions[source]
        x2, y2 = positions[target]
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2 - 11
        if is_blocked:
            edge_tags.append(
                f'<text class="tag blocked" x="{mx:.0f}" y="{my:.0f}" text-anchor="middle">BLOCKED</text>'
            )
        if is_strategy:
            edge_tags.append(
                f'<text class="tag strategy" x="{mx:.0f}" y="{my - (12 if is_blocked else 0):.0f}" '
                'text-anchor="middle">PREFERRED ROUTE</text>'
            )
        elif is_tie:
            edge_tags.append(
                f'<text class="tag tie" x="{mx:.0f}" y="{my:.0f}" text-anchor="middle">TIE-BREAK</text>'
            )
        if edge == planned_first_edge:
            edge_tags.append(
                f'<text class="tag replan" x="{mx:.0f}" y="{my - (12 if is_blocked else 0):.0f}" '
                'text-anchor="middle">REPLANNED ROUTE</text>'
            )

    node_svg = []
    for name in sorted(graph.nodes):
        x, y = positions[name]
        attrs = graph.nodes[name]
        kind = attrs.get("kind", "server")
        sensor = attrs.get("sensor")
        state = node_st.get(name, "not_visited")
        if name == focus_node:
            state = f"{state} focused"
        dx, dy = LABEL_OFFSETS.get(name, (0, 50))
        sensor_svg = ""
        if sensor:
            alert = name in alerts
            enabled = not (sensor == "Sensor C" and sensor_c_enabled is False)
            sensor_class = "sensor" + (" alert" if alert else "") + ("" if enabled else " disabled")
            bx, by = x + 23, y - 23
            sensor_svg = (
                f'<g class="{sensor_class}" data-sensor="{html.escape(sensor)}" '
                f'aria-label="{html.escape(sensor)} protects {html.escape(node_label(name))}">'
                f'<title>{html.escape(sensor)} · protects {html.escape(node_label(name))} · '
                f'{"enabled" if enabled else "disabled"}</title>'
                f'<circle class="sensor-badge" cx="{bx}" cy="{by}" r="9"/>'
                f'<text x="{bx}" y="{by + 3}" text-anchor="middle">{html.escape(sensor[-1])}</text></g>'
            )

        marker_svg = ""
        state_flags = set(state.split())
        if "blocked_target" in state_flags:
            marker_svg = (
                f'<circle class="blocked-marker" cx="{x}" cy="{y}" r="12"/>'
                f'<path class="blocked-x" d="M{x - 4} {y - 4} L{x + 4} {y + 4} '
                f'M{x + 4} {y - 4} L{x - 4} {y + 4}"/>'
            )
        elif kind != "agent":
            marker_svg = _glyph(kind, x, y)

        outer_target = (
            f'<circle class="target-ring" cx="{x}" cy="{y}" r="25"/>' if kind == "target" else ""
        )
        visit_badge = ""
        if visit_counts.get(name, 0) > 1:
            visit_badge = (
                f'<text class="visit-count" x="{x}" y="{y - NODE_R - 7}" '
                f'aria-label="Visited {visit_counts[name]} times">×{visit_counts[name]}</text>'
            )
        label = html.escape(node_label(name))
        role = "Protected node" if sensor else KIND_ROLE.get(kind, "Server")
        if "blocked_target" in state_flags and "visited" in state_flags:
            state_label = "Previously entered; this transition was blocked"
        else:
            state_label = NODE_STATE_LABEL.get(" ".join(flag for flag in state.split() if flag != "focused"), state)
        node_svg.append(
            f'<g class="node {state} shape-{kind}" data-node="{html.escape(name)}" tabindex="0" role="button" '
            + f'aria-label="{label}: {html.escape(state_label)}; {role}">'
            + f'<circle class="state-ring" cx="{x}" cy="{y}" r="{NODE_R + 5}"/>'
            + f'<circle class="body" cx="{x}" cy="{y}" r="{NODE_R}"/>'
            + outer_target + marker_svg + visit_badge
            + f'<text class="label" x="{x + dx}" y="{y + dy}" text-anchor="middle">{label}</text>'
            + '</g>' + sensor_svg
        )

    header_svg = ""
    if header:
        attempt, position, total = header
        header_svg = (
            f'<text class="header" x="14" y="22">Attempt <tspan font-weight="700" style="fill:var(--text)">'
            f"{attempt}</tspan></text>"
            f'<text class="header" x="{width - 14}" y="22" text-anchor="end">Event '
            f'<tspan font-weight="700" style="fill:var(--text)">{position}</tspan> of {total}</text>'
        )

    legend = MAP_LEGEND
    if planned_route:
        legend = legend.replace(
            "</div>", '<span><i class="lg-current"></i>Replanned continuation</span></div>',
        )
    return (
        '<div class="aae-map"><div class="aae-map-scroll">'
        f'<svg viewBox="0 0 {width} {int(height)}" role="img" '
        'aria-label="Circular network map generated from the directed simulation topology">'
        '<defs><pattern id="aae-grid" width="30" height="30" patternUnits="userSpaceOnUse">'
        '<path d="M30 0H0V30" fill="none" style="stroke:var(--grid)" stroke-width="1"/>'
        '</pattern><filter id="aae-glow" x="-40%" y="-40%" width="180%" height="180%">'
        '<feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/>'
        '<feMergeNode in="SourceGraphic"/></feMerge></filter>'
        '<filter id="aae-glow-green" x="-40%" y="-40%" width="180%" height="180%">'
        '<feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/>'
        '<feMergeNode in="SourceGraphic"/></feMerge></filter>'
        '<marker id="aae-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">'
        '<path d="M0,0 L10,5 L0,10 z" style="fill:var(--subtle)"/></marker>'
        '<marker id="aae-arrow-cyan" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">'
        '<path d="M0,0 L10,5 L0,10 z" style="fill:var(--secondary)"/></marker>'
        '<marker id="aae-arrow-red" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">'
        '<path d="M0,0 L10,5 L0,10 z" style="fill:var(--error)"/></marker>'
        '<marker id="aae-arrow-yellow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">'
        '<path d="M0,0 L10,5 L0,10 z" style="fill:var(--warning)"/></marker></defs>'
        f'<rect width="100%" height="100%" fill="url(#aae-grid)"/>'
        f"{header_svg}{''.join(edge_svg)}{''.join(edge_tags)}{''.join(node_svg)}{''.join(signal_svg)}"
        "</svg></div>" + legend + "</div>"
    )


def render_node_details(node, scenario=None, observed=None, state=None, topology_id="aae_v1",
                        sensor_c_enabled=None, sensor_c_detect_prob=None,
                        sensor_c_block_prob=None):
    """Text panel for one node, built from the model and the events shown."""
    graph = build_network(topology_id)
    attrs = graph.nodes[node]
    lines = [f"**{node_label(node)}** · {KIND_ROLE.get(attrs.get('kind'), 'Node')}"]
    if state:
        lines.append(f"State in this view: {NODE_STATE_LABEL.get(state, state)}")
    successors = sorted(graph.successors(node))
    lines.append("Connects to: " + (", ".join(successors) if successors else "nothing (terminal)"))
    sensor = attrs.get("sensor")
    if sensor:
        if sensor == "Sensor C" and topology_id in TOPOLOGY_V3_FAMILY:
            if sensor_c_enabled is False:
                lines.append("Sensor C is installed on the database but disabled for this run.")
            elif sensor_c_detect_prob is not None and sensor_c_block_prob is not None:
                lines.append(
                    f"Sensor C (configured): P(detected) = {sensor_c_detect_prob}, "
                    f"P(blocked | detected) = {sensor_c_block_prob}, "
                    f"P(blocked) = {sensor_c_detect_prob * sensor_c_block_prob:.3f} "
                    "before any active detection boost."
                )
            else:
                lines.append("Sensor C protects the database; its run-specific settings are not recorded here.")
        else:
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
