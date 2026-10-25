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

EVENT_TYPES = ["attempt_start", "decision", "attempt_end"]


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
                "step": int(row["step"]),
                "scenario": row["scenario"],
                "from_node": row["from_node"],
                "to_node": row["to_node"],
                "available_actions": _split_actions(row.get("available_actions")),
                "state": {
                    "scenario": row["scenario"],
                    "node": row["from_node"],
                    "previous_outcome": row.get("state_previous_outcome"),
                    "steps": int(row["state_steps"]) if pd.notna(row.get("state_steps")) else None,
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
    for event in events:
        if attempts is not None and event["attempt"] not in attempts:
            continue
        if event_types is not None and event["event_type"] not in event_types:
            continue
        if outcomes is not None and event["event_type"] == "decision":
            if event["outcome"] not in outcomes:
                continue
        kept.append(event)
    return kept


def q_update_check(event, tolerance=1e-9):
    """Recompute the Q-update of a recorded decision from its own fields.

    Returns None when the event is not a learning update or lacks the values
    needed to check it (for example, historical logs without ``future_q``).
    """
    if event.get("event_type") != "decision" or not event.get("learning_update"):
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
    for event in events:
        if event["attempt"] != attempt or event["event_type"] != "decision":
            continue
        if up_to_index is not None and event["event_index"] > up_to_index:
            break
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
