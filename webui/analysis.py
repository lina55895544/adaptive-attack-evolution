"""Evidence-derived path and defender analysis for one recorded run."""

from collections import Counter, defaultdict
import html

from src.timeline import decision_events
from src.strategy import analyse_strategy
from src.network_model import build_network


def analyze_attempt(events, attempt):
    """Summarize one chronological attempt without simplifying away revisits."""
    decisions = [event for event in decision_events(events) if event.get("attempt") == attempt]
    end = next((event for event in events if event.get("attempt") == attempt
                and event.get("event_type") == "attempt_end"), None)
    route = ["attacker"]
    current = "attacker"
    edge_rows = []
    node_counts = Counter()
    retries = Counter()
    previous_by_node = {}
    switches = []

    for event in decisions:
        source = event.get("from_node")
        destination = event.get("to_node")
        edge = (source, destination)
        edge_rows.append(event)
        node_counts[destination] += 1
        if retries[edge]:
            event["is_retry"] = True
        retries[edge] += 1

        previous = previous_by_node.get(source)
        if previous and previous.get("to_node") != destination:
            switches.append({
                "event_index": event.get("event_index"),
                "from_node": source,
                "previous_action": previous.get("to_node"),
                "action": destination,
                "after_feedback": event.get("prior_feedback"),
                "is_tie": bool(event.get("is_tie")),
            })
        previous_by_node[source] = event

        if event.get("transition_allowed"):
            current = destination
            route.append(destination)
        else:
            # A blocked destination is an attempted edge, never a reached node.
            current = source

    node_rows = []
    for node in sorted({e.get("from_node") for e in decisions} |
                       {e.get("to_node") for e in decisions} | {"attacker"}):
        incoming = [e for e in decisions if e.get("to_node") == node]
        outgoing = [e for e in decisions if e.get("from_node") == node]
        node_rows.append({
            "node": node,
            "visits": sum(1 for n in route if n == node),
            "successful_entries": sum(bool(e.get("transition_allowed")) for e in incoming),
            "blocked_incoming": sum(e.get("outcome") == "BLOCKED" for e in incoming),
            "detections": sum(bool(e.get("detected")) for e in incoming),
            "selected_outgoing": sum(1 for _ in outgoing),
            "event_indices": [e.get("event_index") for e in incoming + outgoing],
        })

    edge_counts = defaultdict(lambda: {"attempts": 0, "entered": 0, "blocked": 0,
                                       "detected": 0, "event_indices": []})
    for event in decisions:
        row = edge_counts[(event.get("from_node"), event.get("to_node"))]
        row["attempts"] += 1
        row["entered"] += int(bool(event.get("transition_allowed")))
        row["blocked"] += int(event.get("outcome") == "BLOCKED")
        row["detected"] += int(bool(event.get("detected")))
        row["event_indices"].append(event.get("event_index"))
    edge_rows_summary = [
        {"from_node": source, "to_node": destination, **counts}
        for (source, destination), counts in sorted(edge_counts.items())
    ]

    blocked = [e for e in decisions if e.get("outcome") == "BLOCKED"]
    detected_allowed = [e for e in decisions
                        if e.get("outcome") == "DETECTED" and e.get("transition_allowed")]
    reached = bool(end and end.get("reached_database"))
    final_node = (end.get("final_node") if end else current)
    return {
        "attempt": attempt,
        "decisions": decisions,
        "route": route,
        "current_node": final_node,
        "reached_database": reached,
        "terminal_reason": end.get("terminal_reason") if end else "incomplete",
        "complete": end is not None,
        "blocked": blocked,
        "detected_allowed": detected_allowed,
        "retries": [e for e in decisions if e.get("is_retry")],
        "switches": switches,
        "nodes": node_rows,
        "edges": edge_rows_summary,
        "strategy": analyse_strategy(events),
    }


def q_evolution_rows(events, attempt=None):
    """Return Q-before/after observations and preference evidence from logged decisions."""
    rows = []
    for event in decision_events(events):
        if attempt is not None and event.get("attempt") != attempt:
            continue
        q_before = event.get("q_values_before") or {}
        action = event.get("to_node")
        q_after = event.get("q_after")
        after_values = dict(q_before)
        if action is not None and q_after is not None and action in after_values:
            after_values[action] = q_after
        before_max = max(q_before.values()) if q_before else None
        after_max = max(after_values.values()) if after_values else None
        before_best = ([a for a, value in q_before.items() if value == before_max]
                       if before_max is not None else [])
        after_best = ([a for a, value in after_values.items() if value == after_max]
                      if after_max is not None else [])
        rows.append({
            "event_index": event.get("event_index"),
            "attempt": event.get("attempt"),
            "state": event.get("state"),
            "q_values_before": dict(q_before),
            "from_node": event.get("from_node"),
            "action": action,
            "outcome": event.get("outcome"),
            "reward": event.get("reward"),
            "q_before": event.get("selected_q_before"),
            "q_after": q_after,
            "selection_reason": event.get("selection_reason"),
            "is_tie": event.get("is_tie"),
            "is_exploration": event.get("is_exploration"),
            "greedy_before": before_best[0] if len(before_best) == 1 else None,
            "greedy_after": after_best[0] if len(after_best) == 1 else None,
            "preference_changed": (before_best[0] != after_best[0]
                                   if len(before_best) == len(after_best) == 1 else None),
            "event_id": event.get("event_id"),
        })
    return rows


def sensor_summary(decisions):
    """Observed response rates per sensor, preserving their actual sample sizes."""
    grouped = defaultdict(lambda: Counter())
    for event in decisions:
        sensor = event.get("sensor_id") or "No sensor recorded"
        row = grouped[sensor]
        row["attempts"] += 1
        row["detected"] += int(bool(event.get("detected")))
        row["blocked"] += int(event.get("outcome") == "BLOCKED")
        row["detected_allowed"] += int(
            event.get("outcome") == "DETECTED" and bool(event.get("transition_allowed"))
        )
    return [
        {"sensor": sensor, **counts,
         "observed_detection_rate": counts["detected"] / counts["attempts"]}
        for sensor, counts in sorted(grouped.items()) if counts["attempts"]
    ]


def activity_series(decisions):
    """Cumulative event counts by recorded decision order, never wall-clock time."""
    counters = Counter()
    rows = []
    for order, event in enumerate(sorted(
        decisions, key=lambda row: row.get("event_index", row.get("sequence_number", 0))
    ), start=1):
        counters["Successful moves"] += int(bool(event.get("transition_allowed")))
        counters["Detections"] += int(bool(event.get("detected")))
        counters["Blocks"] += int(event.get("outcome") == "BLOCKED")
        counters["Q updates"] += int(bool(event.get("learning_update")))
        x = event.get("event_index", event.get("sequence_number", order))
        for series, value in counters.items():
            rows.append({"event_index": x, "series": series, "count": value})
    return rows


def sensor_effectiveness(decisions, topology_id="aae_v1", sensor_c_enabled=None):
    """Observed sensor rates with explicit attempt denominators and N/A when empty."""
    graph = build_network(topology_id)
    sensors = sorted({attrs.get("sensor") for _, attrs in graph.nodes(data=True)
                      if attrs.get("sensor")})
    counts = {sensor: Counter() for sensor in sensors}
    for event in decisions:
        sensor = event.get("sensor_id")
        if sensor not in counts:
            continue
        counts[sensor]["attempts"] += 1
        counts[sensor]["detected"] += int(bool(event.get("detected")))
        counts[sensor]["blocked"] += int(event.get("outcome") == "BLOCKED")
        counts[sensor]["allowed_detected"] += int(
            bool(event.get("detected")) and bool(event.get("transition_allowed"))
        )
    result = []
    for sensor in sensors:
        row = counts[sensor]
        disabled = sensor == "Sensor C" and sensor_c_enabled is False
        n = row["attempts"]
        result.append({
            "sensor": sensor, "attempts": n,
            "detected": row["detected"], "blocked": row["blocked"],
            "allowed_detected": row["allowed_detected"],
            "detection_rate": row["detected"] / n if n else None,
            "block_rate": row["blocked"] / n if n else None,
            "status": "Disabled" if disabled else ("Observed" if n else "No observations"),
        })
    return result


def sensor_gauges_html(rows):
    """Paired detection and blocking radial meters with honest denominators."""
    from webui.tokens import palette

    parts = []
    for row in rows:
        rate = row.get("detection_rate")
        percent = None if rate is None else max(0.0, min(1.0, float(rate)))
        detection_angle = 0 if percent is None else round(percent * 360, 1)
        detection_value = "N/A" if percent is None else f"{percent:.0%}"
        denominator = row.get("attempts", 0)
        block_rate = row.get("block_rate")
        block_percent = None if not denominator or block_rate is None else max(0.0, min(1.0, float(block_rate)))
        block_angle = 0 if block_percent is None else round(block_percent * 360, 1)
        block_value = "N/A" if block_percent is None else f"{block_percent:.0%}"
        disabled = row.get("status") == "Disabled"
        parts.append(
            f'<div class="aae-sensor-gauge" role="img" aria-label="{html.escape(row["sensor"])}: '
            f'detection {detection_value}, detected {row.get("detected", 0)} of {denominator}; '
            f'blocking {block_value}, blocked {row.get("blocked", 0)} of {denominator}; '
            f'status {html.escape(row.get("status", ""))}">'
            f'<b>{html.escape(row["sensor"])}</b>'
            f'<span>{"Disabled" if disabled else html.escape(row.get("status", ""))}</span>'
            f'<div class="aae-sensor-pair">'
            f'<div class="aae-sensor-meter"><div class="aae-gauge" style="--gauge-angle:{detection_angle}deg;--gauge-color:{palette()["primary"]};">'
            f'<div class="aae-gauge-center">{detection_value}</div></div><small>Detection</small>'
            f'<small>{row.get("detected", 0)} / {denominator} transitions</small></div>'
            f'<div class="aae-sensor-meter"><div class="aae-gauge" style="--gauge-angle:{block_angle}deg;--gauge-color:{palette()["error"]};">'
            f'<div class="aae-gauge-center">{block_value}</div></div><small>Blocking</small>'
            f'<small>{row.get("blocked", 0)} / {denominator} transitions</small></div>'
            f'</div></div>'
        )
    return '<div class="aae-sensor-grid">' + "".join(parts) + "</div>"


def network_metrics(decisions, topology_id="aae_v1", attempts=(), successful_attempts=()):
    """Observed visits and edge outcomes against the versioned modeled topology."""
    graph = build_network(topology_id)
    nodes = {node: Counter() for node in graph.nodes}
    edges = {edge: Counter() for edge in graph.edges}
    completed = set(successful_attempts)
    for _ in attempts:
        nodes["attacker"]["visits"] += 1
    for event in sorted(decisions, key=lambda row: row.get("event_index", 0)):
        source, target = event.get("from_node"), event.get("to_node")
        if target in nodes:
            nodes[target]["blocked_incoming"] += int(event.get("outcome") == "BLOCKED")
            nodes[target]["detected"] += int(bool(event.get("detected")))
            nodes[target]["successful_entries"] += int(bool(event.get("transition_allowed")))
            nodes[target]["visits"] += int(bool(event.get("transition_allowed")))
        if (source, target) in edges:
            row = edges[(source, target)]
            row["attempts"] += 1
            row["blocked"] += int(event.get("outcome") == "BLOCKED")
            row["detected"] += int(bool(event.get("detected")))
            row["entered"] += int(bool(event.get("transition_allowed")))
            row["reached_database"] += int(
                bool(event.get("transition_allowed")) and event.get("attempt") in completed
            )
    return (
        {node: dict(counts) for node, counts in nodes.items()},
        {edge: dict(counts) for edge, counts in edges.items()},
    )


def outcome_counts(events):
    """Count only recorded attempt terminal outcomes; incomplete attempts stay explicit."""
    counts = Counter()
    ended = set()
    for event in events:
        if event.get("event_type") == "attempt_end":
            attempt = event.get("attempt")
            ended.add(attempt)
            if event.get("reached_database"):
                counts["Database reached"] += 1
            else:
                reason = event.get("terminal_reason") or "stopped"
                label = "Decision limit" if reason == "max_decisions" else reason.replace("_", " ").title()
                counts[label] += 1
    for attempt in {event.get("attempt") for event in events} - ended:
        counts["Outcome unavailable"] += 1
    return [{"outcome": label, "attempts": count} for label, count in sorted(counts.items())]


def route_diagram(result):
    """Compact route-first diagram with traversed edges separated from blocked probes."""
    path = result.get("route", [])
    nodes = []
    for index, name in enumerate(path):
        visits = path[:index + 1].count(name)
        nodes.append(
            f'<span class="aae-route-node">{html.escape(name.replace("_", " ").title())}'
            f'{f" ×{visits}" if visits > 1 else ""}</span>'
        )
    route_html = '<span class="aae-route-link" aria-hidden="true">→</span>'.join(nodes)
    blocked = "".join(
        '<div class="aae-route-block"><span>'
        + html.escape(str(row.get("from_node", "?" )).replace("_", " ").title())
        + '</span><b>⇢ BLOCKED</b><span>'
        + html.escape(str(row.get("to_node", "?")).replace("_", " ").title())
        + f'</span><small>Event #{row.get("event_index", "?")} · {html.escape(str(row.get("sensor_id") or "sensor unavailable"))}</small></div>'
        for row in result.get("blocked", [])
    )
    return (
        '<div class="aae-route-diagram" role="img" aria-label="Chronological successful route">'
        + route_html + '</div>'
        + (f'<div class="aae-route-branches">{blocked}</div>' if blocked else "")
    )
