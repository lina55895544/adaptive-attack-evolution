"""Classify strategy changes from recorded decision events.

Terms used here
---------------
* **Q-value update**: a learning update changed the Q-value of the chosen
  action. This happens after almost every transition while learning is on,
  and it does not by itself mean the agent changed its behaviour.
* **Preferred action**: the action with the strictly highest Q-value at a
  decision state, computed from the Q-values recorded *before* the decision.
  If two or more actions share the highest value there is no preferred action.
* **Choice point**: a decision state with more than one available action.
* **Route**: the action chosen at the first choice point of an attempt.

Criterion (applied per decision state, comparing an attempt with the last
earlier attempt that visited the same state):

1. ``preferred_action_changed``: the unique greedy preference differs from the
   previous visit to the same state, and the current action follows the new
   preference. The record's ``scope`` distinguishes an update within one
   attempt from a change between attempts.
2. ``tie_break_change``: the chosen action differs, but at least one decision
   had no unique preferred action. This is a random tie-break.
3. ``unexplained_choice_change``: the chosen action differs without a changed
   unique preference or a tie. The code reports these for inspection.

A route change is a change in the route chosen at the first choice point of
consecutive attempts. A route change is only a *strategy change* when it is
of kind 1. Exploration is not considered: the attempts analysed here are greedy.
Random exploration (epsilon-greedy training) would be flagged through the
``explored`` field, which the current live and attack runs never set.

Q-value changes without a change of preferred action are reported as
``value_updates_without_preference_change``. They are learning, not a change
of strategy.
"""

from collections import Counter


CRITERION = {
    "preferred_action_changed": (
        "Learned preference changed at a repeated state and the new preferred "
        "action was taken. The scope field identifies within-attempt versus "
        "cross-attempt changes."
    ),
    "tie_break_change": (
        "Chosen action changed, but no unique preferred action existed. "
        "A random tie-break, not a learned change."
    ),
    "unexplained_choice_change": (
        "Chosen action changed without a preference change. Inspect these rows."
    ),
    "value_updates_without_preference_change": (
        "Q-values changed at a state but the preferred action stayed the same."
    ),
}


def _state_key(event):
    state = event["state"]
    if "defense_mode" in state:
        return (state["scenario"], state["node"], state["defense_mode"], state["progress_steps"])
    return (state["scenario"], state["node"], state.get("previous_outcome"), state.get("steps"))


def _preferred(event):
    """Unique highest-valued action recorded before the decision, or None."""
    q_values = event.get("q_values_before") or {}
    if not q_values:
        return None
    best = max(q_values.values())
    best_actions = [a for a, v in q_values.items() if v == best]
    return best_actions[0] if len(best_actions) == 1 else None


def _is_choice_point(event):
    return len(event.get("available_actions") or []) > 1


def analyse_strategy(events):
    """Return changes, per-attempt routes and counts from recorded events.

    ``events`` is a list of event dicts as produced by ``run_session`` or
    reconstructed from an experiment log. Only ``decision`` events are used.
    """
    decisions = [e for e in events if e.get("event_type") == "decision"]
    if any(e.get("event_type") == "decision_made" for e in events):
        from src.timeline import decision_events
        decisions = decision_events(events)

    last_seen = {}
    changes = []
    value_updates = 0
    value_updates_without_change = 0
    within_attempt_preference_changes = 0
    cross_attempt_preference_changes = 0

    for event in decisions:
        key = _state_key(event)
        chosen = event["to_node"]
        preferred = _preferred(event)
        previous = last_seen.get(key)

        value_changed = False
        if event.get("learning_update") and event.get("q_after") is not None:
            if event["q_after"] != event.get("selected_q_before"):
                value_changed = True
                value_updates += 1

        if previous is not None:
            kind = None
            scope = "within_attempt" if previous["attempt"] == event["attempt"] else "cross_attempt"
            if (
                previous["preferred"] is not None
                and preferred is not None
                and preferred != previous["preferred"]
                and chosen == preferred
            ):
                kind = "preferred_action_changed"
            elif chosen != previous["chosen"]:
                if previous["preferred"] is None or preferred is None:
                    kind = "tie_break_change"
                else:
                    kind = "unexplained_choice_change"

            if kind:
                if kind == "preferred_action_changed":
                    if scope == "within_attempt":
                        within_attempt_preference_changes += 1
                    else:
                        cross_attempt_preference_changes += 1
                changes.append({
                    "event_index": event["event_index"],
                    "attempt": event["attempt"],
                    "previous_attempt": previous["attempt"],
                    "scope": scope,
                    "state": key,
                    "node": key[1],
                    "kind": kind,
                    "previous_choice": previous["chosen"],
                    "choice": chosen,
                    "previous_preferred": previous["preferred"],
                    "preferred": preferred,
                    "choice_point": _is_choice_point(event),
                })
            elif value_changed and preferred == previous["preferred"]:
                value_updates_without_change += 1

        last_seen[key] = {
            "attempt": event["attempt"],
            "chosen": chosen,
            "preferred": preferred,
        }

    routes = _routes_by_attempt(decisions)
    route_changes = _route_changes(routes)

    counts = Counter(change["kind"] for change in changes)
    return {
        "criterion": CRITERION,
        "changes": changes,
        "counts": {
            "preferred_action_changed": counts.get("preferred_action_changed", 0),
            "within_attempt_preference_changes": within_attempt_preference_changes,
            "cross_attempt_preference_changes": cross_attempt_preference_changes,
            "tie_break_change": counts.get("tie_break_change", 0),
            "unexplained_choice_change": counts.get("unexplained_choice_change", 0),
            "value_updates": value_updates,
            "value_updates_without_preference_change": value_updates_without_change,
        },
        "routes": routes,
        "route_changes": route_changes,
    }


def _routes_by_attempt(decisions):
    """Chosen action at the first choice point of each attempt."""
    routes = {}
    for event in decisions:
        if event["attempt"] in routes or not _is_choice_point(event):
            continue
        routes[event["attempt"]] = {
            "attempt": event["attempt"],
            "node": event["from_node"],
            "choice": event["to_node"],
            "preferred": _preferred(event),
            "is_tie": bool(event.get("is_tie")),
            "outcome": event["outcome"],
        }
    return [routes[k] for k in sorted(routes)]


def _route_changes(routes):
    """Attempts whose route differs from the previous attempt's route.

    A change is ``learned`` when the new route is the unique preferred action
    and the previous attempt's choice was not a tie (so the earlier route was
    not a random tie-break either). Otherwise it is a ``tie_break`` change.
    """
    changes = []
    for previous, current in zip(routes, routes[1:]):
        if previous["choice"] != current["choice"]:
            learned = (
                current["preferred"] is not None
                and current["preferred"] == current["choice"]
                and not previous["is_tie"]
            )
            changes.append({
                "attempt": current["attempt"],
                "from_choice": previous["choice"],
                "to_choice": current["choice"],
                "preferred": current["preferred"],
                "is_tie": current["is_tie"],
                "previous_is_tie": previous["is_tie"],
                "kind": "learned" if learned else "tie_break",
                "learned": learned,
            })
    return changes
