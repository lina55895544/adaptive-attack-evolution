"""Data for the Overview dashboard. Pure functions over recorded event lists.

Definitions (all counted from recorded events, never estimated):
* attempts: ``attempt_end`` events (finished attempts)
* reached database: attempts whose ``attempt_end`` says the database was reached
* detected attempts: attempts with at least one DETECTED or BLOCKED transition
* blocked attempts: attempts with at least one BLOCKED transition
* transitions: ``decision`` events (a transition is not an attempt)
"""

import html


def run_metrics(events):
    decisions = [
        e for e in events
        if e.get("event_type") == "decision"
    ]

    ends = [
        e for e in events
        if e.get("event_type") == "attempt_end"
    ]

    detected = {
        e["attempt"]
        for e in decisions
        if e["outcome"] in ("DETECTED", "BLOCKED")
    }

    blocked = {
        e["attempt"]
        for e in decisions
        if e["outcome"] == "BLOCKED"
    }

    return {
        "attempts": len(ends),
        "reached_database": sum(
            1 for e in ends if e.get("reached_database")
        ),
        "detected_attempts": len(detected),
        "blocked_attempts": len(blocked),
        "transitions": len(decisions),
    }


def recent_activity(events, limit=8):
    """The last ``limit`` recorded transitions, oldest first, as display rows."""

    decisions = [
        e for e in events
        if e.get("event_type") == "decision"
    ][-limit:]

    rows = []

    for e in decisions:
        outcome = e["outcome"]

        if (
            e.get("transition_allowed")
            and e["to_node"] == "database"
        ):
            outcome_label = "Database reached"
        else:
            outcome_label = {
                "NOT_DETECTED": "Not detected",
                "DETECTED": "Detected",
                "BLOCKED": "Blocked",
            }[outcome]

        feedback = e.get("prior_feedback")

        rows.append({
            "event": e["event_index"] + 1,
            "attempt": e["attempt"],
            "transition": f"{e['from_node']} → {e['to_node']}",
            "outcome": outcome,
            "label": outcome_label,
            "reward": e.get("reward"),
            "feedback": (
                feedback
                if feedback not in (None, "", "NONE")
                else None
            ),
        })

    return rows


def timeline_html(rows):
    """Compact vertical timeline. Text only comes from the rows."""

    if not rows:
        return ""

    items = []

    for r in rows:
        tone = {
            "NOT_DETECTED": "muted",
            "DETECTED": "red",
            "BLOCKED": "orange",
        }[r["outcome"]]

        if r["label"] == "Database reached":
            tone = "green"

        extra = (
            f" · reward {r['reward']:+.1f}"
            if r.get("reward") is not None
            else ""
        )

        fb = (
            f'<span class="fb">feedback in state: '
            f'{html.escape(str(r["feedback"]))}</span>'
            if r["feedback"]
            else ""
        )

        items.append(
            f'<li class="aae-tl {tone}"><span class="dot"></span>'
            f'<div><b>{html.escape(str(r["label"]))}</b> '
            f'<span class="mono">'
            f'{html.escape(str(r["transition"]))}</span>'
            f'<div class="sub">Attempt '
            f'{html.escape(str(r["attempt"]))} '
            f'· event {html.escape(str(r["event"]))}{extra}</div>'
            f'{fb}</div></li>'
        )

    return (
        '<ol class="aae-tl-list">'
        + "".join(items)
        + "</ol>"
    )


TIMELINE_CSS = """
.aae-tl-list {
    list-style: none;
    margin: .4rem 0 0;
    padding: 0 0 0 .3rem;
    border-left: 1px solid var(--border);
}

.aae-tl {
    position: relative;
    padding: .25rem 0 .7rem 1rem;
    font-size: .9rem;
}

.aae-tl .dot {
    position: absolute;
    left: -5px;
    top: .55rem;
    width: 9px;
    height: 9px;
    border-radius: 50%;
    background: var(--inactive);
}

.aae-tl.red .dot {
    background: var(--error);
}

.aae-tl.orange .dot {
    background: var(--warning);
}

.aae-tl.green .dot {
    background: var(--success);
}

.aae-tl.muted .dot {
    background: var(--secondary);
}

.aae-tl > div {
    margin-left: .9rem;
}

.aae-tl .sub,
.aae-tl .fb {
    color: var(--muted);
    font-size: .78rem;
    display: block;
}

.aae-tl .fb {
    color: var(--warning);
}

.aae-status {
    display: flex;
    align-items: center;
    gap: .6rem;
    font-weight: 600;
}

.aae-status i {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: var(--inactive);
    display: inline-block;
}

.aae-status.on i {
    background: var(--success);
    box-shadow: 0 0 0 4px var(--success-soft);
}
"""