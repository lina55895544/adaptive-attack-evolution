"""Viewer for a simulation that unfolds event by event.

Two sources feed the same viewer:

* a **live run**: a ``SessionStream`` from ``src.session``. Each tick asks the
  engine for the next event(s). The engine computes an event only when the
  viewer asks for it, so what is shown is what the engine has produced so far.
* a **recorded run**: a finished list of events (from ``outputs/runs``).
  Playback moves a cursor through that list. It never calls the engine.

Map, timeline, status and strategy panels all read the same cursor, so they
stay synchronised by construction.

Updates happen inside a Streamlit fragment. A tick reruns only the viewer
fragment. Play and Pause rerun the whole page, because only a full run can
start or stop the periodic fragment timer.
"""

import html

import streamlit as st

from src.strategy import CRITERION, analyse_strategy
from src.timeline import describe
from webui import theme
from webui.network_map import node_label, render_map, render_node_details
from webui.timeline_graph import timeline_graph
from webui.runs import map_view, summarize

VIEW_KEY = "viewer"
TICK_SECONDS = 0.5
SPEEDS = [1, 2, 4, 8]  # events revealed per tick
TIMELINE_WINDOW = 24

COLOUR = {
    "BLOCKED": "#FB7185",
    "DETECTED": "#34D399",
    "NOT_DETECTED": "#4B5563",
}


# ───────────────────────── state ─────────────────────────


def _view():
    return st.session_state.get(VIEW_KEY)


def start_live(factory, config, label, badge="LIVE ENGINE"):
    """Begin a live run. ``factory()`` must return a fresh ``SessionStream``."""
    stream = factory()
    view = {
        "mode": "live",
        "factory": factory,
        "label": label,
        "badge": badge,
        "config": config,
        "scenario": config["scenario"],
        "stream": stream,
        "events": [],
        "cursor": -1,
        "follow": True,
        "playing": True,
        "done": False,
        "per_tick": 1,
        "error": None,
    }
    st.session_state[VIEW_KEY] = view
    _pull(view, 1)
    return view


def load_playback(events, config, label, badge="RECORDED RUN"):
    """Show a finished, recorded sequence. Nothing is recomputed."""
    view = {
        "mode": "playback",
        "factory": None,
        "label": label,
        "badge": badge,
        "config": config,
        "scenario": config["scenario"],
        "stream": None,
        "events": list(events),
        "cursor": 0 if events else -1,
        "follow": False,
        "playing": False,
        "done": True,
        "per_tick": 1,
        "error": None,
    }
    st.session_state[VIEW_KEY] = view
    return view


def clear():
    st.session_state.pop(VIEW_KEY, None)


def run_status(view):
    """One of: ready, running, paused, completed, failed.

    ``ready``: a live run with no event yet. ``completed``: the engine finished
    (or the recorded sequence reached its end). ``failed``: the engine raised.
    """
    if view is None:
        return "ready"
    if view.get("error"):
        return "failed"
    if view["mode"] == "live":
        if not view["events"]:
            return "ready"
        if view["done"]:
            return "completed"
    elif view["done"] and _at_end(view):
        return "completed"
    return "running" if view["playing"] else "paused"


def _pull(view, count):
    """Ask the live engine for up to ``count`` more events."""
    stream = view["stream"]
    if stream is None or view["done"]:
        return
    for _ in range(count):
        try:
            event = stream.next_event()
        except Exception as error:  # the engine failed: stop, keep what was recorded
            view["error"] = f"{type(error).__name__}: {error}"
            view["playing"] = False
            view["done"] = True
            break
        if event is None:
            view["done"] = True
            break
        view["events"].append(event)
        if view["follow"]:
            view["cursor"] = len(view["events"]) - 1
    if view["cursor"] < 0 and view["events"]:
        view["cursor"] = 0


def _at_end(view):
    return view["cursor"] >= len(view["events"]) - 1


def step_forward(view):
    if view["cursor"] < len(view["events"]) - 1:
        view["cursor"] += 1
    elif view["mode"] == "live" and not view["done"]:
        _pull(view, 1)
        view["cursor"] = len(view["events"]) - 1
    if view["mode"] == "live" and _at_end(view) and view["done"]:
        view["playing"] = False


def step_back(view):
    view["follow"] = False
    view["cursor"] = max(0, view["cursor"] - 1)


def restart(view):
    """Restart from the first event. A live run is recomputed from its seed."""
    if view["mode"] == "live":
        view["stream"] = view["factory"]()
        view["events"] = []
        view["cursor"] = -1
        view["follow"] = True
        view["done"] = False
        _pull(view, 1)
    else:
        view["cursor"] = 0
    view["playing"] = False


def _tick(view):
    """Advance by ``per_tick`` events while playing."""
    if not view["playing"]:
        return
    if view["mode"] == "live":
        if view["done"]:
            view["playing"] = False
            return
        _pull(view, view["per_tick"])
        if view["follow"] and view["events"]:
            view["cursor"] = len(view["events"]) - 1
        if view["done"] and _at_end(view):
            view["playing"] = False
    else:
        view["cursor"] = min(len(view["events"]) - 1, view["cursor"] + view["per_tick"])
        if _at_end(view):
            view["playing"] = False


# ───────────────────────── rendering ─────────────────────────


def render(view_key=VIEW_KEY):
    """Render the viewer. The body is always a fragment; its timer runs only while playing."""
    view = _view()
    if view is None:
        return
    # One fragment wrapper for both states. Switching between a fragment and a plain
    # body remounted the controls, which left a stale hidden copy of the Restart button.
    st.fragment(run_every=TICK_SECONDS if view["playing"] else None)(_body)()


def _body():
    view = _view()
    if view is None:
        return
    _apply_graph_click(view)
    _tick(view)

    rerun_app = False
    controls = st.columns([1, 1, 1, 1.2, 1.4])
    # No help= tooltip here: Streamlit renders a second, hidden copy of a button that has one.
    if controls[0].button("Restart", key="vw_restart", width="stretch"):
        restart(view)
        rerun_app = rerun_app or view["playing"]
    if controls[1].button("Back", key="vw_back", width="stretch",
                          disabled=view["cursor"] <= 0):
        step_back(view)
    if controls[2].button("Step", key="vw_step", width="stretch",
                          disabled=(view["mode"] == "playback" and _at_end(view))
                          or (view["mode"] == "live" and view["done"] and _at_end(view))):
        was_playing = view["playing"]
        step_forward(view)
        rerun_app = rerun_app or was_playing
    if view["playing"]:
        label = "Pause"
    elif view["events"] and not view["done"]:
        label = "Resume"
    else:
        label = "Resume" if view["mode"] == "playback" and not _at_end(view) else "Start"
    if controls[3].button(label, key="vw_play", type="primary", width="stretch",
                          disabled=(view["done"] and _at_end(view))):
        view["playing"] = not view["playing"]
        rerun_app = True
    speed = controls[4].select_slider(
        "Playback speed (events per 0.5 s)", options=SPEEDS, value=view["per_tick"],
        key="vw_speed",
    )
    view["per_tick"] = speed
    st.caption("Restart recomputes a live run from its seed. Saved runs are never changed.")

    if rerun_app:
        # Only a full run can register or stop the timer that drives playback.
        st.rerun(scope="app")

    events = view["events"]
    if not events:
        theme.empty_state(
            "Nothing shown yet",
            "The engine has not produced an event. Press Step or Play.",
        )
        return

    # The cursor is authoritative. The slider shows it; only a user move (the
    # callback) changes the cursor, and a move pauses playback.
    st.session_state[SLIDER_KEY] = min(view["cursor"], len(events) - 1)
    st.slider(
        "Event", 0, len(events) - 1, key=SLIDER_KEY, on_change=_slider_moved,
        help="Jump to any event that has been computed or recorded.",
    )

    _status(view)
    _map_and_panels(view)


SLIDER_KEY = "vw_slider"


def _slider_moved():
    view = _view()
    if view is None:
        return
    if st.session_state[SLIDER_KEY] == view["cursor"]:
        return  # a rerun that did not move the slider must not stop playback
    view["cursor"] = st.session_state[SLIDER_KEY]
    view["playing"] = False
    view["follow"] = False


def _status(view):
    events = view["events"]
    cursor = view["cursor"]
    shown = events[: cursor + 1]
    summary = summarize(shown)
    finished = view["done"] if view["mode"] == "live" else True
    current = events[cursor]
    badge_text = view["badge"]
    left, right = st.columns([3, 2])
    with left:
        theme.show_badge(badge_text, view["label"])
    with right:
        status = run_status(view)
        if view.get("error"):
            st.error(f"Engine stopped: {view['error']}")
        st.caption(
            f"Status: {status.capitalize()} · isolated simulation · "
            f"{len(events)} events computed" if view["mode"] == "live"
            else f"Status: {status.capitalize()} · recorded run"
        )
    metrics = st.columns(5)
    metrics[0].metric("Attempt", current["attempt"])
    metrics[1].metric("Finished", summary["attempts"])
    metrics[2].metric("Reached DB", summary["reached_database"])
    metrics[3].metric("Blocked", summary["blocked_attempts"])
    metrics[4].metric("Reward", f"{summary['total_reward']:+.1f}")
    st.caption(
        f"Scenario {view['scenario']} · policy: {view['config'].get('policy', '—')} · "
        f"learning {'on' if view['config'].get('learning') else 'off'} · "
        f"event {cursor + 1} of {len(events)}"
        + ("" if finished else " (more may follow)")
    )


def _map_and_panels(view):
    events = view["events"]
    cursor = view["cursor"]
    current = events[cursor]
    shown = events[: cursor + 1]
    analysis = analyse_strategy(shown)
    view_info = map_view(events, current["attempt"], current["event_index"],
                         scenario=view["scenario"], changes=analysis["changes"])
    total = len(events) if (view["mode"] == "playback" or view["done"]) else f"{len(events)}+"
    st.markdown(
        render_map(
            scenario=view["scenario"],
            route=view_info["route"],
            blocked_at=view_info["blocked_at"],
            selected_edge=view_info["selected_edge"],
            strategy_edge=view_info["strategy_edge"],
            tie_edge=view_info["tie_edge"],
            previous_routes=view_info["previous_routes"],
            observed=view_info["observed"],
            current=view_info["current"],
            reached_database=view_info["reached_database"],
            alerts=view_info["alerts"],
            header=(current["attempt"], cursor + 1, total),
            selected_kind=view_info["selected_kind"],
        ),
        unsafe_allow_html=True,
    )

    _timeline(events, cursor)
    left, right = st.columns([1.2, 1])
    with left:
        _event_panel(current, analysis, events)
    with right:
        _strategy_panel(analysis)
    _node_inspector(view, view_info, current)


GRAPH_KEY = "vw_graph"


def _apply_graph_click(view):
    """Apply a click on the timeline graph once, before any control reads the cursor."""
    clicked = st.session_state.get(GRAPH_KEY)
    if not clicked or clicked.get("nonce") == st.session_state.get("vw_graph_nonce"):
        return
    st.session_state["vw_graph_nonce"] = clicked.get("nonce")
    index = clicked.get("index")
    events = view["events"]
    if index is not None and 0 <= index < len(events) and index != view["cursor"]:
        view["cursor"] = index
        view["playing"] = False
        view["follow"] = False


def _timeline(events, cursor):
    """Graphical timeline of the run. A click is applied at the start of the body."""
    st.markdown("**Timeline** · every computed event, in order. The ringed marker is the current one.")
    timeline_graph(events, events, selected=cursor, key=GRAPH_KEY)


def _event_panel(event, analysis, events):
    kind = event["event_type"].replace("_", " ")
    st.markdown(f"**Selected event:** {kind}")
    st.write(describe(event))

    change = next((c for c in analysis["changes"]
                   if c["event_index"] == event["event_index"]), None)
    if change and change["kind"] == "preferred_action_changed":
        theme.note(
            f"STRATEGY CHANGE at {change['node']} (attempt {change['attempt']}): the preferred "
            f"route moved from {change['previous_preferred']} to {change['preferred']} and was taken.",
            "amber",
        )
    elif change and change["kind"] == "tie_break_change":
        theme.note(
            f"Random tie-break at {change['node']} (attempt {change['attempt']}): no route had a "
            "higher Q-value, so the choice changed without a learned preference.",
            "",
        )
    if event["event_type"] == "decision":
        if event.get("learning_update") and event.get("q_after") is not None:
            before = event["selected_q_before"]
            after = event["q_after"]
            st.markdown(
                f"Q-value update for `{event['to_node']}`: {before:.3f} → **{after:.3f}** "
                f"(reward {event['reward']:+.1f}"
                + (", terminal" if event["terminated"] else "")
                + ")."
            )
        else:
            st.caption(f"Reward {event['reward']:+.1f}. No learning update in this run.")
        if event["terminated"]:
            st.caption(f"This transition ended the attempt: {event['terminal_reason']}.")
        if event.get("sensor_id"):
            st.caption(f"Sensor: {event['sensor_id']}")
    route_change = next((r for r in analysis["route_changes"]
                         if r["attempt"] == event["attempt"]), None)
    if route_change:
        theme.note(
            f"Route changed in attempt {event['attempt']}: {route_change['from_choice']} → "
            f"{route_change['to_choice']} ({route_change['kind'].replace('_', ' ')}).",
            "cyan",
        )


def _strategy_panel(analysis):
    counts = analysis["counts"]
    st.markdown("**Learning so far**")
    st.markdown(
        f"- Q-value updates: **{counts['value_updates']}**\n"
        f"- Strategy changes (preferred route changed and was taken): "
        f"**{counts['preferred_action_changed']}**\n"
        f"- Random tie-breaks (not learned): **{counts['tie_break_change']}**\n"
        f"- Route changes between attempts: **{len(analysis['route_changes'])}**"
    )
    with st.expander("What counts as a strategy change"):
        for key in ("preferred_action_changed", "tie_break_change", "value_updates_without_preference_change"):
            st.markdown(f"- `{key}`: {CRITERION[key]}")


def _node_inspector(view, view_info, current):
    from webui.network_map import build_network  # local import keeps module light

    nodes = sorted(build_network().nodes)
    default = view_info["current"] if view_info["current"] in nodes else nodes[0]
    choice = st.selectbox(
        "Inspect a node",
        nodes,
        index=nodes.index(default),
        format_func=node_label,
        key="vw_node",
    )
    state = None
    if choice in view_info["route"]:
        state = "current" if choice == view_info["current"] else "visited"
    if choice == view_info["blocked_at"]:
        state = "blocked_target"
    st.markdown(
        render_node_details(
            choice,
            scenario=view["scenario"],
            observed=view_info["observed"].get(choice),
            state=state,
        )
    )
