"""Timeline events: one schema for live runs, saved runs and experiment logs.

Two sources produce the same event dictionaries:

* ``run_session`` (live runs and saved runs in ``outputs/runs``) records
  every event directly.
* ``events_from_attempt_log`` rebuilds the events of a historical experiment
  from ``attempt_log.csv`` and ``attempt_summary.csv``. Only fields that the
  log actually contains are filled. Missing fields stay ``None`` and are never
  estimated.

Nothing here invents an event. Attempt boundaries are derived from the attempt
number in the log, and every decision row becomes exactly one decision event.
"""

import json

import pandas as pd

EVENT_TYPES = [
    "attempt_start", "action_selected", "decision_made", "decision",
    "defense_responded", "feedback_observed", "q_updated", "q_update_skipped",
    "replan_triggered", "route_replanned", "route_completed",
    "attempt_terminated", "attempt_end",
]


def decision_events(events, up_to_index=None):
    """Project canonical decision/response/Q phases into decision rows for analysis.

    Older saved runs already contain a composite ``decision`` row and pass
    through unchanged. New logs retain separate immutable causal events.
    """
    def included(event):
        return (up_to_index is None or
                event.get("event_index", event.get("sequence_number", 0)) <= up_to_index)

    responses = {e.get("decision_id"): e for e in events
                 if e.get("event_type") == "defense_responded" and included(e)}
    updates = {e.get("decision_id"): e for e in events
               if e.get("event_type") in ("q_updated", "q_update_skipped") and included(e)}
    projected = []
    for event in events:
        if not included(event):
            continue
        if event.get("event_type") == "decision" and "outcome" in event:
            projected.append(event)
            continue
        if event.get("event_type") != "decision_made":
            continue
        response = responses.get(event.get("decision_id"))
        if response is None:
            continue
        row = dict(event)
        row["event_type"] = "decision"
        response = response or {}
        update = updates.get(event.get("decision_id"), {})
        for source, target in (
            ("outcome", "outcome"), ("detected", "detected"),
            ("transition_allowed", "transition_allowed"), ("sensor_id", "sensor_id"),
            ("reward", "reward"), ("reward_components", "reward_components"),
            ("current_node_after", "current_node_after"), ("state_after", "state_after"),
            ("episode_status", "episode_status"), ("terminated", "terminated"),
            ("terminal_reason", "terminal_reason"), ("decision_count", "decision_count"),
            ("progress_steps", "progress_steps"), ("entered_node", "entered_node"),
            ("defense_mode_before", "defense_mode_before"),
            ("defense_mode_after", "defense_mode_after"),
            ("effective_detection_probability", "effective_detection_probability"),
            ("effective_blocking_probability", "effective_blocking_probability"),
            ("attempted_node", "attempted_node"),
        ):
            if source in response:
                row[target] = response[source]
        for source, target in (
            ("q_after", "q_after"), ("future_q", "future_q"),
            ("target", "target"), ("alpha", "alpha"), ("gamma", "gamma"),
            ("td_error", "td_error"), ("learning_update", "learning_update"),
        ):
            if source in update:
                row[target] = update[source]
        row["q_before_update"] = row.get("selected_q_before")
        row["q_after_update"] = row.get("q_after")
        projected.append(row)
    return sorted(projected, key=lambda e: e.get("sequence_number", e.get("event_index", 0)))


def _split_actions(text):
    if not isinstance(text, str) or not text:
        return []
    return text.split("|")


def _greedy_info(q_values):
    if not q_values:
        return None, False
    best = max(q_values.values())
    best_actions = [a for a, v in q_values.items() if v == best]
    if len(best_actions) == 1:
        return best_actions[0], False
    return None, True


def _as_bool(value):
    if isinstance(value, str):
        return value.strip().lower() == "true"
    return bool(value)


def events_from_attempt_log(log, summary=None, run_id="historical", learning=False,
                            alpha=None, gamma=None):
    """Rebuild timeline events from an attack-evolution attempt log.

    ``log`` is the DataFrame of ``attempt_log.csv``. ``summary`` (optional) is
    ``attempt_summary.csv``; when present it provides the attempt_end events.
    ``learning`` and ``alpha``/``gamma`` come from ``run_config.json`` because the
    CSV does not store them.
    """
    events = []
    index = 0

    def add(event):
        nonlocal index
        event["event_index"] = index
        event["sequence_number"] = index
        event["event_id"] = f"{run_id}:{index}"
        event["event_schema_version"] = 1
        event.setdefault("simulation_timestamp", index)
        event.setdefault("elapsed_simulation_time", index)
        index += 1
        events.append(event)

    summary_by_attempt = {}
    if summary is not None:
        summary_by_attempt = {int(r["attempt"]): r for r in summary.to_dict("records")}

    for attempt, rows in log.groupby("attempt", sort=True):
        attempt = int(attempt)
        first = rows.iloc[0]
        add({
            "event_type": "attempt_start",
            "run_id": run_id,
            "attempt": attempt,
            "scenario": first["scenario"],
            "node": "attacker",
        })
        for row in rows.to_dict("records"):
            q_values = json.loads(row["q_values_before"]) if row.get("q_values_before") else {}
            greedy, is_tie = _greedy_info(q_values)
            q_after = row.get("q_after")
            selected_before = row.get("selected_q_before")
            add({
                "event_type": "decision",
                "run_id": run_id,
                "attempt": attempt,
                "attempt_id": f"{run_id}:attempt:{attempt}",
                "decision_id": f"{run_id}:attempt:{attempt}:decision:{int(row['step'])}",
                "step": int(row["step"]),
                "scenario": row["scenario"],
                "from_node": row["from_node"],
                "to_node": row["to_node"],
                "available_actions": _split_actions(row.get("available_actions")),
                "state": {
                    "scenario": row["scenario"],
                    "node": row["from_node"],
                    "defense_mode": (_as_bool(row.get("state_defense_mode"))
                                     if pd.notna(row.get("state_defense_mode")) else None),
                    "progress_steps": (int(row["state_progress_steps"])
                                       if pd.notna(row.get("state_progress_steps")) else None),
                    "previous_outcome": row.get("state_previous_outcome"),
                    "steps": (int(row["state_steps"]) if pd.notna(row.get("state_steps")) else None),
                },
                "prior_feedback": row.get("prior_feedback"),
                "q_values_before": q_values,
                "selected_q_before": float(selected_before) if pd.notna(selected_before) else None,
                "greedy_action": greedy,
                "is_tie": is_tie,
                "outcome": row["outcome"],
                "detected": _as_bool(row["detected"]),
                "transition_allowed": _as_bool(row["transition_allowed"]),
                "sensor_id": None,
                "reward": float(row["reward"]),
                "q_after": float(q_after) if pd.notna(q_after) else None,
                "learning_update": bool(learning),
                "alpha": alpha,
                "gamma": gamma,
                "future_q": None,
                "target": None,
                "episode_status": row["episode_status"],
                "terminated": row["episode_status"] != "active",
                "terminal_reason": row.get("terminal_reason") if pd.notna(row.get("terminal_reason")) else "",
                "current_node_after": row["to_node"] if _as_bool(row["transition_allowed"]) else row["from_node"],
                "entered_node": row["to_node"] if _as_bool(row["transition_allowed"]) else None,
                "attempted_node": row["to_node"],
                "sequence_number": int(row.get("sequence_number", index - 1)),
                "simulation_timestamp": row.get("simulation_timestamp"),
            })
        summary_row = summary_by_attempt.get(attempt)
        if summary_row is not None:
            add({
                "event_type": "attempt_end",
                "run_id": run_id,
                "attempt": attempt,
                "scenario": first["scenario"],
                "final_node": summary_row["final_node"],
                "terminal_reason": summary_row["terminal_reason"],
                "steps": int(summary_row["steps"]),
                "total_reward": float(summary_row["total_reward"]),
                "reached_database": _as_bool(summary_row["reached_database"]),
                "route_choice": summary_row.get("route_choice") or "",
                "route_outcome": summary_row.get("route_outcome") or "NONE",
            })
    return events


def sensor_for(graph, node):
    """Sensor guarding a node, from the network model (None if unguarded)."""
    return graph.nodes[node].get("sensor")


def describe(event):
    """One-sentence description built only from the recorded event fields."""
    kind = event["event_type"]
    if kind == "attempt_start":
        return f"Attempt {event['attempt']} starts at {event['node']}."
    if kind == "attempt_end":
        status = "reached the database" if event["reached_database"] else (
            f"ended at {event['final_node']}"
        )
        return (
            f"Attempt {event['attempt']} {status} "
            f"(reason: {event['terminal_reason'] or 'not recorded'}, "
            f"reward {event['total_reward']:+.1f})."
        )
    if kind == "action_selected":
        route = " → ".join(event.get("planned_route", []))
        return (f"Attempt {event['attempt']}: selected {event.get('to_node', 'unknown')} "
                f"from the planned route {route or '(route unavailable)'}.")
    if kind == "defense_responded":
        outcome = event.get("outcome", "unknown")
        target = event.get("requested_node", "unknown")
        disposition = "allowed" if event.get("transition_allowed") else "blocked"
        return f"Attempt {event['attempt']}: defense {outcome}; {disposition} transition to {target}."
    if kind == "feedback_observed":
        return (f"Attempt {event['attempt']}: observed {event.get('observed_feedback', 'unknown')} "
                f"after attempting {event.get('from_node', 'unknown')} → "
                f"{event.get('attempted_node', 'unknown')}.")
    if kind == "replan_triggered":
        return (f"Attempt {event['attempt']}: replanning triggered by "
                f"{event.get('trigger', 'recorded feedback')}.")
    if kind == "route_replanned":
        route = " → ".join(event.get("selected_route", []))
        return (f"Attempt {event['attempt']}: replanned route "
                f"{route or '(no route)'}; cause {event.get('route_change_cause', 'not recorded')}.")
    if kind == "route_completed":
        return (f"Attempt {event['attempt']}: reached {event.get('target_node', 'target')} "
                f"via {' → '.join(event.get('actual_path', []))}.")
    if kind == "attempt_terminated":
        return (f"Attempt {event['attempt']} terminated: "
                f"{event.get('terminal_reason', 'reason not recorded')}.")
    if kind == "decision_made":
        return (f"Attempt {event['attempt']}: selected {event.get('to_node', 'unknown')} "
                f"from {event.get('from_node', 'unknown')} ({event.get('selection_reason', 'reason not recorded')}).")
    if kind in ("q_updated", "q_update_skipped"):
        prefix = "Q updated" if kind == "q_updated" else "Q update skipped"
        return (f"Attempt {event['attempt']}: {prefix} for {event.get('action', 'unknown')} "
                f"(reward {event.get('reward', 0):+.1f}).")
    move = f"{event['from_node']} → {event['to_node']}"
    if event["outcome"] == "BLOCKED":
        text = f"Attempt {event['attempt']}: {move} BLOCKED"
    elif event["outcome"] == "DETECTED":
        text = f"Attempt {event['attempt']}: {move} detected, transition allowed"
    else:
        text = f"Attempt {event['attempt']}: {move} not detected"
    if event.get("sensor_id"):
        text += f" ({event['sensor_id']})"
    text += f"; reward {event['reward']:+.1f}"
    if event.get("terminated"):
        text += f"; attempt terminated ({event['terminal_reason'] or 'reason not recorded'})"
    return text + "."


def event_frame(events):
    """Flat table of events for display and filtering."""
    rows = []
    for event in events:
        row = {
            "event_index": event["event_index"],
            "attempt": event["attempt"],
            "event_type": event["event_type"],
            "outcome": event.get("outcome") or "",
            "from_node": event.get("from_node") or event.get("node") or "",
            "to_node": event.get("to_node") or event.get("final_node") or "",
            "sensor": event.get("sensor_id") or "",
            "reward": event.get("reward"),
            "q_before": event.get("selected_q_before"),
            "q_after": event.get("q_after"),
            "terminated": bool(event.get("terminated", False)),
            "terminal_reason": event.get("terminal_reason") or "",
            "description": describe(event),
        }
        rows.append(row)
    return pd.DataFrame(rows)


def filter_events(events, attempts=None, outcomes=None, event_types=None):
    """Keep events matching the selected attempts, outcomes and types.

    ``None`` means "no filter". Attempt start/end events follow their attempt
    only through the attempt filter, not the outcome filter.
    """
    kept = []
    response_outcome = {e.get("decision_id"): e.get("outcome") for e in events
                        if e.get("event_type") == "defense_responded"}
    for event in events:
        if attempts is not None and event["attempt"] not in attempts:
            continue
        if event_types is not None and event["event_type"] not in event_types:
            continue
        if outcomes is not None and event["event_type"] in ("decision", "defense_responded"):
            if event.get("outcome") not in outcomes:
                continue
        if outcomes is not None and event["event_type"] == "decision_made":
            if response_outcome.get(event.get("decision_id")) not in outcomes:
                continue
        if outcomes is not None and event["event_type"] in ("q_updated", "q_update_skipped"):
            if response_outcome.get(event.get("decision_id")) not in outcomes:
                continue
        kept.append(event)
    return kept


def q_update_check(event, tolerance=1e-9):
    """Recompute the Q-update of a recorded decision from its own fields.

    Returns None when the event is not a learning update or lacks the values
    needed to check it (for example, historical logs without ``future_q``).
    """
    if event.get("event_type") not in ("decision", "q_updated") or not event.get("learning_update"):
        return None
    if event.get("future_q") is None or event.get("alpha") is None:
        return {"checkable": False}
    old = event["selected_q_before"]
    target = event["reward"] + event["gamma"] * event["future_q"]
    recomputed = old + event["alpha"] * (target - old)
    recorded = event["q_after"]
    return {
        "checkable": True,
        "old": old,
        "reward": event["reward"],
        "gamma": event["gamma"],
        "future_q": event["future_q"],
        "alpha": event["alpha"],
        "target": target,
        "td_error": target - old,
        "recomputed": recomputed,
        "recorded": recorded,
        "matches": abs(recomputed - recorded) <= tolerance,
    }


def attempt_path(events, attempt, up_to_index=None):
    """Route of one attempt up to an event index (inclusive).

    Returns ``(nodes, blocked_at, decisions)``: the nodes reached, the node a
    BLOCKED transition was attempted into (or None), and the decision events
    considered. Only the given attempt is read.
    """
    nodes = ["attacker"]
    blocked_at = None
    decisions = []
    for event in decision_events(events, up_to_index=up_to_index):
        if event["attempt"] != attempt:
            continue
        decisions.append(event)
        if event["transition_allowed"]:
            nodes.append(event["to_node"])
        else:
            blocked_at = event["to_node"]
    return nodes, blocked_at, decisions


def search_events(events, query):
    """Events whose recorded text or node names contain ``query`` (case-insensitive).

    Searches only fields the engine recorded: the description, the attempt number,
    the nodes, the outcome and the terminal reason. An empty query matches everything.
    """
    text = (query or "").strip().lower()
    if not text:
        return list(events)
    matched = []
    for event in events:
        fields = [
            describe(event),
            f"attempt {event['attempt']}",
            event.get("node"),
            event.get("from_node"),
            event.get("to_node"),
            event.get("final_node"),
            event.get("outcome"),
            event.get("terminal_reason"),
        ]
        haystack = " ".join(str(f) for f in fields if f not in (None, "")).lower()
        if text in haystack:
            matched.append(event)
    return matched
