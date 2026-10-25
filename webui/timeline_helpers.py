"""Shared display helpers for recorded Q-value updates."""

import streamlit as st

from src.timeline import q_update_check
from webui import theme
from webui.sources import load_source, source_options


def learning_events(events):
    return [
        e for e in events
        if e["event_type"] == "decision" and e.get("learning_update")
    ]


def recorded_update_panel(max_sources=10):
    """Show one recorded Q-value update, taken from a real recorded source.

    The values come from the event itself. When the source does not store the
    future value, the panel says the update cannot be recomputed.
    """
    theme.section(
        "recorded", "RECORDED UPDATE", "A real Q-value update from a recorded run",
        "The numbers below are the values the engine stored for this transition, "
        "not a hypothetical example.",
    )
    options = [o for o in source_options()][:max_sources]
    if not options:
        theme.empty_state(
            "No recorded source",
            "Save a live run or generate experiment outputs to see a real update here.",
        )
        return

    pick = st.selectbox(
        "Recorded source",
        [o["key"] for o in options],
        format_func=lambda k: next(o["label"] for o in options if o["key"] == k),
        key="lab_recorded_source",
    )
    loaded = load_source(next(o for o in options if o["key"] == pick))
    updates = learning_events(loaded["events"])
    if not updates:
        st.info("This source has no learning updates (for example, a baseline policy run).")
        return

    labels = {
        e["event_index"]: f"attempt {e['attempt']} · {e['from_node']} → {e['to_node']} · {e['outcome']}"
        for e in updates
    }
    index = st.selectbox("Learning update", list(labels), format_func=lambda i: labels[i],
                         key="lab_recorded_event")
    event = next(e for e in updates if e["event_index"] == index)
    check = q_update_check(event)

    cols = st.columns(4)
    cols[0].metric("Q before", f"{event['selected_q_before']:.4f}")
    cols[1].metric("Reward", f"{event['reward']:+.1f}")
    cols[2].metric("Q after (recorded)", f"{event['q_after']:.4f}" if event["q_after"] is not None else "—")
    cols[3].metric("Terminal", "yes" if event["terminated"] else "no")

    if not check or not check["checkable"]:
        st.caption(
            "This source does not store the future value (max Q of the next state), so the "
            "update cannot be recomputed. The recorded before/after values are shown above."
        )
        return
    st.latex(r"Q_{\text{new}} = Q + \alpha\,[\,r + \gamma\,\max Q(s',a') - Q\,]")
    st.write(
        f"Q = {check['old']:.4f}, r = {check['reward']:+.1f}, γ = {check['gamma']}, "
        f"max Q(s′,a′) = {check['future_q']:.4f}, α = {check['alpha']}. "
        f"Target = {check['target']:.4f}; new Q = {check['recomputed']:.4f}."
    )
    if check["matches"]:
        st.success("The recorded new Q-value matches the update rule.")
    else:
        st.error("The recorded new Q-value does not match the update rule.")
