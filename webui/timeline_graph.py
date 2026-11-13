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
# The payload and SVG schema changed with the grouped decision model. A new
# component name forces Streamlit clients to load the matching frontend bundle
# instead of reusing an iframe that still understands the old per-phase shape.
_component = components.declare_component("aae_timeline_v2", path=str(_DIR))

_SHORT_NODES = {
    "attacker": "Attacker", "internet": "Internet", "web_server": "Web",
    "mail_server": "Mail", "authentication_server": "Auth",
    "application_server": "App", "file_server": "File",
    "internal_server": "Internal", "database": "Database",
    "server_b": "Server B",
}


def _kind(event):
    if event["event_type"] == "attempt_start":
        return "start"
    if event["event_type"] == "decision_made":
        return "choice"
    if event["event_type"] == "attempt_end":
        return "success" if event.get("reached_database") else "stop"
    if event["event_type"] in ("q_updated", "q_update_skipped"):
        return "learn"
    if event["event_type"] == "defense_responded":
        return "response"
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


def build_lanes(all_events, visible_events, highlight_indices=None):
    """Group the supplied chronological events; filters only dim non-matches."""
    summaries = _attempt_summaries(all_events)
    highlighted = None if highlight_indices is None else set(highlight_indices)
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
                    "highlight": highlighted is None or event.get("event_index") in highlighted,
                    "label": (
                        f"{_SHORT_NODES.get(event.get('from_node'), '?')} → "
                        f"{_SHORT_NODES.get(event.get('to_node'), '?')}"
                        if event.get("event_type") == "decision" else
                        ("Start" if event.get("event_type") == "attempt_start" else
                         ("Database reached" if event.get("reached_database") else "Stopped"))
                    ),
                    "step": event.get("step", event.get("decision_count")),
                }
                for event in grouped[attempt]
            ],
        })
    return lanes


def timeline_graph(all_events, visible_events, selected, key, legend=True,
                   highlight_indices=None):
    """Render the graph. Returns ``{"index", "nonce"}`` for the latest click, or None."""
    return _component(
        lanes=build_lanes(all_events, visible_events, highlight_indices),
        selected=selected,
        palette=palette(),
        legend=legend,
        key=key,
        default=None,
    )


def _phase_kind(event):
    event_type = event.get("event_type")
    if event_type == "attempt_start":
        return "start"
    if event_type == "attempt_end":
        return "success" if event.get("reached_database") else "stop"
    if event_type == "decision_made":
        return "choice"
    if event_type == "action_selected":
        return "choice"
    if event_type == "feedback_observed":
        return "feedback"
    if event_type in ("replan_triggered", "route_replanned"):
        return "replan"
    if event_type == "route_completed":
        return "success"
    if event_type == "attempt_terminated":
        return "stop"
    if event_type == "defense_responded":
        if event.get("outcome") == "BLOCKED":
            return "blocked"
        if event.get("detected") or event.get("outcome") == "DETECTED":
            return "detected_move" if event.get("transition_allowed") else "detected"
        return "move" if event.get("transition_allowed") else "pending"
    if event_type in ("q_updated", "q_update_skipped"):
        return "q_update" if event.get("learning_update") else "q_skipped"
    if event_type == "decision":
        if event.get("outcome") == "BLOCKED":
            return "blocked"
        if event.get("outcome") == "DETECTED":
            return "detected_move" if event.get("transition_allowed") else "detected"
        return "move" if event.get("transition_allowed") else "pending"
    return "event"


def build_timeline(events, attempt, highlight_indices=None, strategy_indices=None):
    """Create an ordered, decision-grouped timeline from this attempt's real events."""
    rows = sorted(
        (event for event in events if event.get("attempt") == attempt),
        key=lambda event: event.get("event_index", event.get("sequence_number", 0)),
    )
    highlighted = None if highlight_indices is None else set(highlight_indices)
    strategies = set(strategy_indices or ())
    groups, decisions = [], {}

    def phase(event, kind=None, label=None):
        index = event.get("event_index", event.get("sequence_number", 0))
        try:
            title = describe(event)
        except (KeyError, TypeError, ValueError):
            title = event.get("event_type", "Recorded event").replace("_", " ")
        return {
            "i": index, "kind": kind or _phase_kind(event),
            "label": label or event.get("event_type", "Event").replace("_", " "),
            "title": title,
            "highlight": highlighted is None or index in highlighted,
            "step": event.get("decision_count", event.get("step")),
            "from": event.get("from_node", event.get("node")),
            "to": event.get("to_node", event.get("requested_node", event.get("final_node"))),
            "sensor": event.get("sensor_id"),
            "reward": event.get("reward", event.get("total_reward")),
            "event_type": event.get("event_type"),
            "decision_id": decision_id,
            "outcome": event.get("outcome"),
            "allowed": event.get("transition_allowed"),
            "position": event.get("current_node_after", event.get("entered_node",
                                      event.get("final_node"))),
            "q_before": event.get("q_before", event.get("selected_q_before")),
            "q_after": event.get("q_after"),
            "strategy_change": index in strategies,
        }

    for event in rows:
        event_type = event.get("event_type")
        decision_id = event.get("decision_id")
        if event_type == "attempt_start":
            groups.append({"label": "Start", "phases": [phase(event)]})
        elif event_type == "attempt_end":
            reason = event.get("terminal_reason") or ""
            label = ("Database reached" if event.get("reached_database") else
                     "Decision limit" if reason == "max_decisions" else
                     "Stopped" if reason else "Outcome unavailable")
            groups.append({"label": label, "phases": [phase(event, label=label)]})
        elif decision_id:
            group = decisions.get(decision_id)
            if group is None:
                number = event.get("decision_count", event.get("step"))
                if number is None:
                    number = len(decisions) + 1
                group = {"label": f"Decision {number}", "phases": [], "_id": decision_id}
                decisions[decision_id] = group
                groups.append(group)
            group["phases"].append(phase(event))
        elif event_type == "decision":
            number = event.get("decision_count", event.get("step"))
            number = number if number is not None else len(decisions) + 1
            group = {"label": f"Decision {number}", "phases": [phase(event)]}
            if event.get("detected"):
                detected_kind = "detected_move" if event.get("transition_allowed") else "detected"
                group["phases"].append(phase(event, detected_kind, "Detected"))
            if event.get("learning_update"):
                group["phases"].append(phase(event, "q_update", "Q updated"))
            groups.append(group)
        else:
            groups.append({"label": event_type.replace("_", " "), "phases": [phase(event)]})

    for group in groups:
        group.pop("_id", None)
        group["phases"].sort(key=lambda item: item["i"])
    return groups


def build_timeline_lanes(events, selected_attempt=None, selected_index=None,
                         highlight_indices=None, strategy_indices=None,
                         in_progress_attempt=None):
    """Build evidence-backed swimlanes with one main marker per decision.

    Decision, defense, and learning records remain attached as ordered phases. The
    returned primary marker is the most meaningful recorded outcome; auxiliary
    badges retain their own event indexes so they can be selected precisely.
    """
    attempts = sorted({event.get("attempt") for event in events
                       if event.get("attempt") is not None})
    if strategy_indices is None:
        from src.strategy import analyse_strategy
        strategy_indices = {
            change.get("event_index") for change in analyse_strategy(events)["changes"]
            if change.get("kind") == "preferred_action_changed"
        }
    lanes = []
    highlighted = None if highlight_indices is None else set(highlight_indices)
    for attempt in attempts:
        rows = sorted((event for event in events if event.get("attempt") == attempt),
                      key=lambda event: event.get("event_index", event.get("sequence_number", 0)))
        decision_groups = {}
        other_groups = []
        for sequence, event in enumerate(rows):
            event_type = event.get("event_type")
            if event_type in ("attempt_start", "attempt_end"):
                other_groups.append({"kind": "start" if event_type == "attempt_start" else "terminal",
                                     "events": [event], "sequence": sequence})
            elif event_type in (
                "decision_made", "decision", "action_selected", "defense_responded",
                "feedback_observed", "q_updated", "q_update_skipped",
                "replan_triggered", "route_replanned", "route_completed",
                "attempt_terminated",
            ):
                decision_id = event.get("decision_id")
                key = ("decision", decision_id) if decision_id is not None else (
                    "event", event.get("event_index", sequence))
                group = decision_groups.setdefault(
                    key, {"kind": "decision", "events": [], "sequence": sequence},
                )
                group["events"].append(event)
                group["sequence"] = min(group["sequence"], sequence)
            else:
                other_groups.append({"kind": "event", "events": [event], "sequence": sequence})

        groups = sorted([*other_groups, *decision_groups.values()], key=lambda group: group["sequence"])
        lane_groups = []
        decision_number = 0
        for order, group in enumerate(groups):
            phases = sorted(group["events"],
                            key=lambda row: row.get("event_index", row.get("sequence_number", 0)))
            start = group["kind"] == "start"
            terminal = group["kind"] == "terminal"
            decision = group["kind"] == "decision"
            if decision:
                decision_number += 1
            choice = next((row for row in phases if row.get("event_type") in
                           ("decision_made", "decision")), None)
            response = next((row for row in phases if row.get("event_type") ==
                             "defense_responded"), None)
            composite = next((row for row in phases if row.get("event_type") == "decision"), None)
            response = response or composite
            q_event = next((row for row in phases if row.get("event_type") == "q_updated"), None)
            replan_event = next((row for row in phases
                                 if row.get("event_type") == "route_replanned"), None)
            if q_event is None and composite and composite.get("learning_update"):
                q_event = composite
            if start:
                primary = phases[0]
                marker_kind = "start"
            elif terminal:
                primary = phases[0]
                marker_kind = "success" if primary.get("reached_database") else "stop"
            elif decision:
                primary = response or choice or phases[0]
                outcome = primary.get("outcome")
                detected = bool(primary.get("detected")) or outcome == "DETECTED"
                allowed = primary.get("transition_allowed")
                if outcome == "BLOCKED" or allowed is False and outcome == "BLOCKED":
                    marker_kind = "blocked"
                elif detected:
                    marker_kind = "detected_move" if allowed is True else "detected"
                elif allowed is True:
                    marker_kind = "move"
                else:
                    marker_kind = "pending"
            else:
                primary = phases[0]
                marker_kind = _phase_kind(primary)

            step = next((row.get("decision_count", row.get("step")) for row in phases
                         if row.get("decision_count", row.get("step")) is not None), None)
            if step is None and composite:
                step = composite.get("decision_count", composite.get("step"))
            event_indices = [row.get("event_index", row.get("sequence_number", 0))
                             for row in phases]
            event_order = min(event_indices) if event_indices else 0
            local_sequence = min(group["sequence"], len(rows) - 1) if rows else 0
            end_event = phases[0] if terminal else None
            end_reason = str((end_event or {}).get("terminal_reason") or "").lower()
            end_label = ("Reached Database" if (end_event or {}).get("reached_database") else
                         "Decision limit reached" if end_reason in ("max_decisions", "decision_limit") else
                         "Blocked / stopped" if "block" in end_reason else
                         "Stopped" if end_event else "Outcome not recorded")
            reward = ((end_event or {}).get("total_reward") if terminal else
                      next((row.get("reward") for row in reversed(phases)
                            if row.get("reward") is not None), None))
            learning_update = bool(q_event is not None and (
                q_event.get("event_type") == "q_updated" or
                q_event.get("learning_update") or q_event.get("q_after") is not None
            ))
            detected = any(bool(row.get("detected")) or row.get("outcome") == "DETECTED"
                           for row in phases)
            blocked = any(row.get("outcome") == "BLOCKED" for row in phases)
            route_change = any(row.get("event_index") in strategy_indices for row in phases)
            decision_index = step if decision else (
                0 if start else
                (end_event or {}).get("steps", decision_number) if terminal else None
            )
            from_node = next((row.get("from_node") for row in phases if row.get("from_node")), None)
            to_node = next((row.get("requested_node", row.get("to_node", row.get("action")))
                            for row in phases
                            if row.get("requested_node", row.get("to_node", row.get("action")))), None)
            source_position = from_node or next((row.get("node") for row in phases if row.get("node")), None)
            actual_position = next((row.get("current_node_after", row.get("entered_node"))
                                    for row in reversed(phases)
                                    if row.get("current_node_after", row.get("entered_node"))), None)
            if actual_position is None and response is not None:
                actual_position = to_node if response.get("transition_allowed") else source_position
            q_before = next((row.get("q_before", row.get("selected_q_before"))
                             for row in phases if row.get("q_before", row.get("selected_q_before")) is not None), None)
            q_after = next((row.get("q_after") for row in reversed(phases)
                            if row.get("q_after") is not None), None)
            lane_groups.append({
                "label": ("Start" if start else end_label if terminal else
                          f"Decision {step}" if decision and step is not None else
                          "Decision" if decision else str(primary.get("event_type", "Event"))),
                "role": "start" if start else "terminal" if terminal else
                        "decision" if decision else "event",
                "kind": marker_kind,
                # Selecting a replanned decision marker lands on the actual
                # route_replanned event, so the map can show both the failed
                # edge and the newly selected continuation at that same cursor.
                "i": ((replan_event or primary).get(
                    "event_index", (replan_event or primary).get("sequence_number", event_order))),
                "event_order": event_order,
                "event_sequence": local_sequence,
                "decision_index": decision_index,
                "selected": any(index == selected_index for index in event_indices),
                "primary_attempt": attempt,
                "from": from_node,
                "to": to_node,
                "position": actual_position or (end_event or {}).get("final_node") or source_position,
                "source_position": source_position,
                "outcome": next((row.get("outcome") for row in reversed(phases)
                                  if row.get("outcome")), None),
                "allowed": next((row.get("transition_allowed") for row in reversed(phases)
                                 if row.get("transition_allowed") is not None), None),
                "detected": detected,
                "blocked": blocked,
                "sensor": next((row.get("sensor_id") for row in phases if row.get("sensor_id")), None),
                "reward": reward,
                "q_update": learning_update,
                "q_index": (q_event or {}).get("event_index", (q_event or {}).get("sequence_number")),
                "q_before": q_before,
                "q_after": q_after,
                "replan_index": (replan_event or {}).get(
                    "event_index", (replan_event or {}).get("sequence_number")),
                "replanned_route": list((replan_event or {}).get("selected_route") or []),
                "replan_cause": (replan_event or {}).get("route_change_cause"),
                "strategy_change": route_change,
                "strategy_kind": "preferred_action_changed" if route_change else None,
                "phases": [{
                    "i": row.get("event_index", row.get("sequence_number", 0)),
                    "kind": _phase_kind(row),
                    "event_type": row.get("event_type"),
                    "title": describe(row) if row.get("event_type") not in
                        ("decision", "decision_made", "defense_responded", "q_updated", "q_update_skipped")
                        else row.get("event_type", "").replace("_", " "),
                    "outcome": row.get("outcome"),
                    "reward": row.get("reward"),
                    "q_before": row.get("q_before", row.get("selected_q_before")),
                    "q_after": row.get("q_after"),
                    "learning_update": bool(row.get("learning_update")),
                    "strategy_change": row.get("event_index") in strategy_indices,
                } for row in phases],
                "highlight": (highlighted is None or any(index in highlighted for index in event_indices)),
            })

        end = next((event for event in reversed(rows)
                    if event.get("event_type") == "attempt_end"), None)
        started = any(event.get("event_type") == "attempt_start" for event in rows)
        decisions = [group for group in lane_groups if group["role"] == "decision"]
        detected = sum(group["detected"] for group in decisions)
        blocked = sum(group["blocked"] for group in decisions)
        q_updates = sum(group["q_update"] for group in decisions)
        if end is None:
            is_in_progress = started and attempt == in_progress_attempt
            outcome = "In progress" if is_in_progress else "Outcome not recorded"
            outcome_kind = "in_progress" if is_in_progress else "unknown"
        elif end.get("reached_database"):
            outcome = "Reached Database"
            outcome_kind = "success"
        elif end.get("terminal_reason") in ("max_decisions", "decision_limit"):
            outcome = "Decision limit reached"
            outcome_kind = "stopped"
        else:
            outcome = "Blocked / stopped" if "block" in str(end.get("terminal_reason") or "").lower() else "Stopped"
            outcome_kind = "stopped"
        lanes.append({
            "attempt": attempt,
            "outcome": outcome,
            "outcome_kind": outcome_kind,
            "reward": end.get("total_reward") if end else None,
            "selected": attempt == selected_attempt,
            "decisions": len(decisions),
            "detections": detected,
            "blocks": blocked,
            "q_updates": q_updates,
            "complete": end is not None,
            "in_progress": started and end is None and attempt == in_progress_attempt,
            "groups": lane_groups,
            "decision_count": len(decisions),
            "max_decision": max((group["decision_index"] for group in decisions
                                  if group["decision_index"] is not None), default=0),
            "event_count": len(rows),
            "features": {
                "detection": detected > 0,
                "block": blocked > 0,
                "q_update": q_updates > 0,
                "strategy": any(group["strategy_change"] for group in lane_groups),
            },
        })
    return lanes


def timeline_swimlanes(events, selected_attempt, selected_index, key,
                       highlight_indices=None, strategy_indices=None,
                       in_progress_attempt=None):
    """Render the multi-attempt connected swimlane component."""
    value = _component(
        schema_version=2,
        lanes=build_timeline_lanes(events, selected_attempt, selected_index,
                                   highlight_indices, strategy_indices,
                                   in_progress_attempt),
        selected_attempt=selected_attempt,
        selected=selected_index,
        palette=palette(),
        key=key,
        default=None,
    )
    return value if isinstance(value, dict) else {
        "attempt": selected_attempt, "index": selected_index,
    }


def attempt_timeline(events, attempt, selected, key, highlight_indices=None):
    """Compatibility wrapper for a single-attempt connected timeline."""
    return timeline_swimlanes(events, attempt, selected, key, highlight_indices)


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
    if event["event_type"] == "decision_made":
        return [
            ("From", show(event.get("from_node"))),
            ("Selected destination", show(event.get("to_node"))),
            ("Selection reason", show(event.get("selection_reason"))),
            ("Actions available", ", ".join(event.get("available_actions") or [])),
            ("Q-values before", show(event.get("q_values_before"))),
        ]
    if event["event_type"] == "defense_responded":
        return [
            ("Requested transition", f"{show(event.get('from_node'))} → {show(event.get('requested_node'))}"),
            ("Defense outcome", show(event.get("outcome"))),
            ("Sensor", show(event.get("sensor_id"))),
            ("Transition allowed", "yes" if event.get("transition_allowed") else "no"),
            ("Node after response", show(event.get("current_node_after"))),
        ]
    if event["event_type"] in ("q_updated", "q_update_skipped"):
        return [
            ("State", show(event.get("state"))),
            ("Action", show(event.get("action"))),
            ("Q before / after", f"{show(event.get('q_before'))} / {show(event.get('q_after'))}"),
            ("Reward / target / TD error", f"{show(event.get('reward'))} / {show(event.get('target'))} / {show(event.get('td_error'))}"),
            ("Learning update", "yes" if event.get("learning_update") else "no"),
        ]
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
