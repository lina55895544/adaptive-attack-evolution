"""Evidence-first analytics over saved evaluation rows and event logs."""

import pandas as pd

from src.strategy import analyse_strategy
from src.timeline import decision_events


def filter_evaluations(frames, scenarios=None, policies=None):
    """Concatenate saved frames after applying filters; never creates rows."""
    available = [frame.copy() for frame in frames if frame is not None and not frame.empty]
    if not available:
        return pd.DataFrame()
    combined = pd.concat(available, ignore_index=True)
    if scenarios is not None and "scenario" in combined:
        combined = combined[combined["scenario"].isin(scenarios)]
    if policies is not None and "policy" in combined:
        combined = combined[combined["policy"].isin(policies)]
    return combined.reset_index(drop=True)


def summarize_performance(frame, policy=None, scenario=None):
    """Compute attempt-weighted descriptive metrics for one compatible scope."""
    if frame is None or frame.empty:
        return {"status": "unavailable", "reason": "No evaluation rows in this scope."}
    view = frame
    if policy is not None and "policy" in view:
        view = view[view["policy"] == policy]
    if scenario is not None and "scenario" in view:
        view = view[view["scenario"] == scenario]
    if view.empty:
        return {"status": "unavailable", "reason": "No rows match this policy and scenario."}

    attempts_column = "episodes" if "episodes" in view else "attempts" if "attempts" in view else None
    weights = (pd.to_numeric(view[attempts_column], errors="coerce").fillna(0)
               if attempts_column else pd.Series(1, index=view.index))
    attempts = int(weights.sum()) if attempts_column else None
    result = {
        "status": "ok",
        "attempts": attempts,
        "seeds": int(view["seed"].nunique()) if "seed" in view else 1,
        "policies": sorted(view["policy"].dropna().unique().tolist()) if "policy" in view else [],
    }
    if "success_rate" in view and weights.sum():
        result["reach_rate"] = float(
            pd.to_numeric(view["success_rate"], errors="coerce").fillna(0).mul(weights).sum()
            / weights.sum()
        )
    else:
        result["reach_rate"] = None
    decisions = (int(pd.to_numeric(view["decision_count"], errors="coerce").fillna(0).sum())
                 if "decision_count" in view else None)
    result["decisions"] = decisions
    result["mean_decisions"] = decisions / attempts if decisions is not None and attempts else None
    if "average_reward" in view and weights.sum():
        reward = pd.to_numeric(view["average_reward"], errors="coerce")
        result["mean_reward"] = float(reward.mul(weights).sum() / weights.sum())
    else:
        result["mean_reward"] = None
    detected = (int(pd.to_numeric(view["detection_count"], errors="coerce").fillna(0).sum())
                if "detection_count" in view else None)
    result["detected_or_blocked"] = detected
    result["detection_rate"] = detected / decisions if detected is not None and decisions else None
    blocked = (int(pd.to_numeric(view["blocked_transitions"], errors="coerce").fillna(0).sum())
               if "blocked_transitions" in view else None)
    result["blocked"] = blocked
    result["block_rate"] = blocked / decisions if blocked is not None and decisions else None
    return result


def policy_comparison(frame, scenario, metric="success_rate", policies=None):
    """Return per-seed means, standard deviations, and seed counts for charts."""
    if frame is None or frame.empty or metric not in frame or "policy" not in frame:
        return pd.DataFrame()
    view = frame[frame["scenario"] == scenario].copy() if "scenario" in frame else frame.copy()
    if policies is not None:
        view = view[view["policy"].isin(policies)]
    if view.empty:
        return pd.DataFrame()
    if "seed" not in view:
        view["seed"] = 0
    per_seed = view.groupby(["seed", "policy"], as_index=False)[metric].mean()
    summary = per_seed.groupby("policy")[metric].agg(["mean", "std", "count"]).reset_index()
    return summary.rename(columns={"mean": f"{metric}_mean", "std": f"{metric}_std",
                                  "count": "n_seeds"})


def defense_shares(frame):
    """Build mutually exclusive shares when detection and block counts are separable.

    In v3 event summaries, detection_count includes blocked transitions and blocks
    are a subset. Legacy rows without a block count retain a combined category.
    """
    if frame is None or frame.empty:
        return pd.DataFrame()
    required = {"scenario", "policy", "decision_count", "detection_count"}
    if not required.issubset(frame.columns):
        return pd.DataFrame()
    rows = []
    for record in frame.to_dict("records"):
        denominator = int(record.get("decision_count") or 0)
        detected_total = int(record.get("detection_count") or 0)
        if denominator <= 0:
            continue
        blocked_value = record.get("blocked_transitions")
        base = {"scenario": record["scenario"], "policy": record["policy"],
                "denominator": denominator, "detected_or_blocked": detected_total}
        if blocked_value is None or pd.isna(blocked_value):
            rows.append({**base, "outcome": "Not detected",
                         "count": max(0, denominator - detected_total)})
            rows.append({**base, "outcome": "Detected / blocked (combined)",
                         "count": min(denominator, detected_total)})
        else:
            blocked = min(denominator, max(0, int(blocked_value)))
            detected_only = min(denominator - blocked, max(0, detected_total - blocked))
            not_detected = denominator - blocked - detected_only
            for label, count in (("Not detected", not_detected),
                                 ("Detected · movement allowed", detected_only),
                                 ("Blocked", blocked)):
                rows.append({**base, "blocked": blocked, "outcome": label, "count": count})
    result = pd.DataFrame(rows)
    if not result.empty:
        result["share"] = result["count"] / result["denominator"]
    return result


def learning_evidence(events):
    """Count Q and behavior evidence from explicitly recorded event fields."""
    events = list(events or [])
    decisions = decision_events(events)
    q_updates = [event for event in events if event.get("event_type") == "q_updated"]
    q_event_types_present = any(
        event.get("event_type") in ("q_updated", "q_update_skipped") for event in events
    )
    q_by_decision = {event.get("decision_id"): event for event in q_updates
                     if event.get("decision_id") is not None}
    blocked_q = sum(
        1 for decision in decisions
        if decision.get("outcome") == "BLOCKED"
        and decision.get("decision_id") in q_by_decision
    )
    strategy = analyse_strategy(events)
    exploration_values = [event.get("is_exploration") for event in decisions
                          if event.get("is_exploration") is not None]
    tie_reasons = [event.get("selection_reason") for event in decisions
                   if event.get("selection_reason") is not None]
    tie_flags = [event.get("is_tie") for event in decisions
                 if event.get("is_tie") is not None]
    if decisions and len(tie_reasons) == len(decisions):
        random_tie_breaks = sum(reason == "greedy_tie_break" for reason in tie_reasons)
    elif decisions and len(tie_flags) == len(decisions):
        # Older event schemas recorded tie presence but not the selection reason.
        # Exclude explicit exploratory choices, which are not greedy tie-breaks.
        random_tie_breaks = sum(
            bool(event.get("is_tie")) and not bool(event.get("is_exploration"))
            for event in decisions
        )
    else:
        random_tie_breaks = None
    return {
        "decisions": len(decisions),
        "q_updates": len(q_updates) if q_event_types_present else
        sum(bool(event.get("learning_update")) for event in decisions),
        "blocked_decisions_followed_by_q": blocked_q,
        "verified_preferred_action_changes": strategy["counts"]["preferred_action_changed"],
        "route_changes": len(strategy.get("route_changes", [])),
        "random_tie_breaks": random_tie_breaks,
        "exploratory_actions": sum(bool(value) for value in exploration_values)
        if len(exploration_values) == len(decisions) and decisions else None,
        "strategy": strategy,
        "decision_rows": decisions,
    }


def feedback_sequence(events, decision_id):
    """Return a defensive response and the next recorded decision, if available."""
    rows = decision_events(events)
    selected = next((row for row in rows if row.get("decision_id") == decision_id), None)
    if selected is None:
        return None
    order = selected.get("sequence_number", selected.get("event_index", 0))
    later = sorted(
        (row for row in rows
         if row.get("sequence_number", row.get("event_index", 0)) > order),
        key=lambda row: row.get("sequence_number", row.get("event_index", 0)),
    )
    next_row = next((row for row in later if row.get("attempt") == selected.get("attempt")), None)
    relation = "same_attempt" if next_row else None
    if next_row is None and later:
        next_row = later[0]
        relation = "cross_attempt_chronology"
    return {
        "decision": selected,
        "next_decision": next_row,
        "next_relation": relation,
        "same_attempt_continuation": relation == "same_attempt",
    }
