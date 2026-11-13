"""Compact, evidence-linked inspector shared by Simulation and Attack Replay."""

import html

import streamlit as st

from src.strategy import analyse_strategy
from webui.replay_state import event_order


def _label(value):
    if value in (None, ""):
        return "Not recorded"
    return str(value).replace("_", " ").title()


def _first(rows, names):
    return next((row for row in rows if row.get("event_type") in names), None)


def decision_evidence(events, selected, strategy=None):
    """Resolve recorded action, response, Q feedback, and the actual next choice."""
    attempt = selected.get("attempt")
    rows = sorted((row for row in events if row.get("attempt") == attempt), key=event_order)
    selected_index = event_order(selected)
    decision_id = selected.get("decision_id")
    related = ([row for row in rows if row.get("decision_id") == decision_id]
               if decision_id is not None else [selected])
    if not related and selected.get("event_type") in ("decision", "decision_made"):
        related = [selected]
    related = sorted(related, key=event_order)
    action = _first(related, ("decision_made", "decision"))
    response = _first(related, ("defense_responded",)) or _first(related, ("decision",))
    update = _first(related, ("q_updated",))
    replanned = _first(related, ("route_replanned",))
    if update is None and any(row.get("event_type") == "decision" and
                              row.get("learning_update") for row in related):
        update = next(row for row in related if row.get("event_type") == "decision" and
                      row.get("learning_update"))

    source = (action or response or {}).get("from_node") or selected.get("from_node")
    target = ((response or {}).get("requested_node") or
              (action or {}).get("to_node") or selected.get("to_node"))
    outcome = (response or {}).get("outcome")
    allowed = (response or {}).get("transition_allowed")
    detected = bool((response or {}).get("detected")) or outcome == "DETECTED"
    blocked = outcome == "BLOCKED" or allowed is False and outcome == "BLOCKED"
    if blocked:
        defense = "Detected + blocked" if detected else "Blocked"
    elif detected:
        defense = "Detected · movement allowed" if allowed is True else "Detected · movement not recorded"
    elif allowed is True:
        defense = "Not detected · movement allowed"
    else:
        defense = "Defense response not recorded"
    position = (response or {}).get("current_node_after")
    if position is None:
        position = source if blocked else target if allowed is True else None
    if update is None:
        learning = "No recorded Q update"
        q_before = q_after = None
    else:
        q_before = update.get("q_before", update.get("selected_q_before"))
        q_after = update.get("q_after")
        learning = (f"Q {q_before:.3f} → {q_after:.3f}"
                    if q_before is not None and q_after is not None else
                    "Q update recorded · numeric values unavailable")

    group_end = max((event_order(row) for row in related), default=selected_index)
    future = [row for row in rows if event_order(row) > group_end and
              row.get("event_type") in ("decision_made", "decision")]
    next_action = future[0] if future else None
    next_text = (f"{_label(next_action.get('from_node'))} → "
                 f"{_label(next_action.get('to_node'))}" if next_action else
                 "No next recorded decision")
    replanned_route = " → ".join(_label(node) for node in
                                  (replanned or {}).get("selected_route", []))
    replan_cause = (replanned or {}).get("route_change_cause")
    next_detail = (
        f"Replanned route: {replanned_route} · cause: {_label(replan_cause)}"
        if replanned_route else "Actual next recorded choice, when present"
    )

    analysis = strategy or analyse_strategy(events)
    indices = {row.get("event_index") for row in related}
    changes = [change for change in analysis.get("changes", [])
               if change.get("event_index") in indices]
    if any(change.get("kind") == "preferred_action_changed" for change in changes):
        preference = "Verified preferred-action change"
    elif any(change.get("kind") == "tie_break_change" for change in changes):
        preference = "Choice changed by a random tie-break; not a learned preference change"
    elif update is not None:
        preference = "Q update recorded · no verified preferred-action change"
    else:
        preference = "No recorded preferred-action change"

    reward = (response or {}).get("reward")
    if reward is None and action:
        reward = action.get("reward")
    phases = [{"event": event_order(row), "type": row.get("event_type"),
               "outcome": row.get("outcome")} for row in related]
    return {
        "attempt": attempt,
        "decision_index": (action or response or {}).get("decision_count",
                           (action or response or {}).get("step")),
        "action": f"{_label(source)} → {_label(target)}" if source or target else "Action not recorded",
        "source": source,
        "target": target,
        "defense": defense,
        "detected": detected,
        "blocked": blocked,
        "allowed": allowed,
        "position": _label(position),
        "position_text": (f"Remained at {_label(position)}" if blocked else
                          f"Moved to {_label(position)}" if allowed is True else
                          "Resulting position not recorded"),
        "sensor": _label((response or {}).get("sensor_id")),
        "reward": reward,
        "learning": learning,
        "q_before": q_before,
        "q_after": q_after,
        "q_recorded": update is not None,
        "preference": preference,
        "next_action": next_text,
        "replanned_route": replanned_route,
        "replan_cause": replan_cause,
        "next_detail": next_detail,
        "next_event_index": event_order(next_action) if next_action else None,
        "phases": phases,
        "event_range": (min((phase["event"] for phase in phases), default=selected_index),
                        max((phase["event"] for phase in phases), default=selected_index)),
    }


def render_decision_inspector(events, selected, strategy=None):
    evidence = decision_evidence(events, selected, strategy)
    st.markdown("#### Selected event · recorded evidence")
    cards = [
        ("ATTACK ACTION", evidence["action"], "Attempted transition"),
        ("DEFENSE RESPONSE", evidence["defense"],
         f"{evidence['sensor']} · movement {'allowed' if evidence['allowed'] is True else 'blocked' if evidence['blocked'] else 'not recorded'}"),
        ("ATTACKER POSITION", evidence["position_text"], evidence["position"]),
        ("LEARNING FEEDBACK", evidence["learning"], evidence["preference"]),
        ("NEXT DECISION", evidence["next_action"], evidence["next_detail"]),
    ]
    for group in (cards[:3], cards[3:]):
        columns = st.columns(len(group))
        for column, (title, value, detail) in zip(columns, group):
            with column:
                with st.container(border=True):
                    st.caption(title)
                    st.markdown(f"**{value}**")
                    st.caption(detail)
    flow = [
        ("Attempted", evidence["action"]),
        ("Defense", evidence["defense"]),
        ("Reward", f"{evidence['reward']:+.2f}" if evidence["reward"] is not None else "Not recorded"),
        ("Q update", evidence["learning"]),
        ("Next choice", evidence["next_action"]),
    ]
    pieces = []
    for index, (title, value) in enumerate(flow):
        pieces.append(
            '<div class="aae-feedback-step"><small>' + html.escape(title) +
            '</small><strong>' + html.escape(value) + '</strong></div>'
        )
        if index < len(flow) - 1:
            pieces.append('<span class="aae-feedback-arrow" aria-hidden="true">→</span>')
    st.markdown('<div class="aae-feedback-flow">' + "".join(pieces) + '</div>',
                unsafe_allow_html=True)
    st.caption(
        f"Events {evidence['event_range'][0]}–{evidence['event_range'][1]} in attempt "
        f"{evidence['attempt']}. The sequence reports recorded events; it does not assert "
        "that a later choice was caused by learning."
    )
    return evidence
