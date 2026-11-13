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

from datetime import datetime, timezone

import streamlit as st

from src.strategy import CRITERION, analyse_strategy
from src.timeline import decision_events
from webui import theme
from webui.network_map import node_label, render_map, render_node_details
from webui.runs import map_view, new_run_id, summarize
from webui.timeline_graph import timeline_swimlanes
from webui.network_replay import render_network_replay
from webui.replay_state import event_position, resolve_selection
from webui.replay_inspector import render_decision_inspector

VIEW_KEY = "viewer"
SESSION_RUNS_KEY = "session_simulation_runs"
ACTIVE_SESSION_RUN_KEY = "active_session_simulation_run"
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
    run_id = config.get("run_id") or stream.run_id
    view["run_id"] = run_id
    view["started_at"] = config.get("started_at")
    st.session_state[VIEW_KEY] = view
    archived = dict(st.session_state.get(SESSION_RUNS_KEY, {}))
    archived[run_id] = view
    st.session_state[SESSION_RUNS_KEY] = archived
    st.session_state[ACTIVE_SESSION_RUN_KEY] = run_id
    _pull(view, 1)
    return view


def session_run_sources():
    """Return session-only run records, newest first, without copying events."""
    runs = st.session_state.get(SESSION_RUNS_KEY, {})
    active = st.session_state.get(ACTIVE_SESSION_RUN_KEY)
    return [
        {"run_id": run_id, "view": view, "is_current": run_id == active}
        for run_id, view in reversed(list(runs.items()))
    ]


def timeline_handoff(view):
    """Build the exact source/attempt/event handoff for the visible cursor."""
    if not view or not view.get("events") or view.get("cursor", -1) < 0:
        return None
    event = view["events"][view["cursor"]]
    run_id = view.get("run_id") or view.get("config", {}).get("run_id")
    if not run_id:
        return None
    return {
        "source_key": f"session:{run_id}",
        "attempt": event.get("attempt"),
        "event_index": event.get("event_index", event.get("sequence_number", 0)),
    }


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
    """Start a new identified live run, or rewind a recorded playback."""
    if view["mode"] == "live":
        config = dict(view["config"])
        config["run_id"] = new_run_id("live")
        config["started_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        factory = view["factory"]
        stream = factory(config["run_id"])
        fresh = start_live(
            lambda: stream, config,
            label=simulation_run_label(config), badge=view.get("badge", "LIVE ENGINE"),
        )
        fresh["factory"] = factory
        return fresh
    else:
        view["cursor"] = 0
    view["playing"] = False
    return view


def simulation_run_label(config):
    started = str(config.get("started_at") or "session time").replace("T", " ").replace("+00:00", " UTC")
    return (f"Live run · {started} · {config.get('policy', 'policy')} · "
            f"{config.get('scenario', 'scenario')} · seed {config.get('seed', '—')} · "
            f"{config.get('run_id', 'run')}")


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
    events = view["events"]
    if not events:
        theme.empty_state(
            "Nothing shown yet",
            "The engine has not produced an event. Press Step or Play.",
        )
        return

    _status(view)
    map_selection = _map_and_panels(view)
    current = events[view["cursor"]]
    map_nonce = map_selection.get("nonce") if isinstance(map_selection, dict) else None
    map_is_new = map_nonce is not None and map_nonce != view.get("map_nonce")
    if map_is_new:
        view["map_nonce"] = map_nonce
    if map_is_new and isinstance(map_selection, dict):
        if map_selection.get("node"):
            view["focus_node"] = map_selection["node"]
        selected_map_event = map_selection.get("index")
        if selected_map_event != current.get("event_index"):
            cursor = event_position(events, current.get("attempt"), selected_map_event)
            if cursor is not None:
                view["cursor"] = cursor
                view["follow"] = False
                view["playing"] = False
                st.rerun(scope="fragment")
    selected_event = timeline_swimlanes(
        events, current.get("attempt"), current.get("event_index"),
        key=f"vw_graph_{view.get('label', 'run')}",
        in_progress_attempt=(current.get("attempt")
                             if view["mode"] == "live" and not view["done"] else None),
    )
    timeline_nonce = selected_event.get("nonce")
    timeline_is_new = timeline_nonce is not None and timeline_nonce != view.get("timeline_nonce")
    if timeline_is_new:
        view["timeline_nonce"] = timeline_nonce
    if timeline_is_new and selected_event.get("index") != current.get("event_index"):
        selection = resolve_selection(
            events, selected_event.get("attempt"), selected_event.get("index"),
        )
        cursor = event_position(events, selection["attempt"], selection["index"])
        if cursor is not None:
            view["cursor"] = cursor
            view["follow"] = False
            view["playing"] = False
            st.rerun(scope="fragment")

    controls = st.columns(4)
    if controls[0].button("Reset", key="vw_restart", width="stretch"):
        restart(view)
        rerun_app = rerun_app or view["playing"]
    if controls[1].button("Previous", key="vw_back", width="stretch",
                          disabled=view["cursor"] <= 0):
        step_back(view)
    if controls[2].button("Next", key="vw_step", width="stretch",
                          disabled=(view["mode"] == "playback" and _at_end(view))
                          or (view["mode"] == "live" and view["done"] and _at_end(view))):
        was_playing = view["playing"]
        step_forward(view)
        rerun_app = rerun_app or was_playing
    label = "Pause" if view["playing"] else "Play"
    if controls[3].button(label, key="vw_play", type="primary", width="stretch",
                          disabled=(view["done"] and _at_end(view))):
        view["playing"] = not view["playing"]
        rerun_app = True
    view["per_tick"] = st.select_slider(
        "Playback speed", options=SPEEDS, value=view["per_tick"], key="vw_speed",
    )
    st.session_state[SLIDER_KEY] = min(view["cursor"], len(events) - 1)
    st.slider("Event scrubber", 0, len(events) - 1, key=SLIDER_KEY,
              on_change=_slider_moved)
    st.caption("Reset recomputes a live run from its seed. Saved runs are never changed.")
    _replay_details(view)
    if rerun_app:
        st.rerun(scope="app")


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
    finished = view["done"] if view["mode"] == "live" else True
    current = events[cursor]
    attempt_events = [event for event in shown if event.get("attempt") == current["attempt"]]
    decisions = decision_events(attempt_events)
    end = next((event for event in attempt_events if event.get("event_type") == "attempt_end"), None)
    reward_values = [event.get("reward") for event in decisions if event.get("reward") is not None]
    outcome = (("Reached" if end.get("reached_database") else "Not reached")
               if end else ("In progress" if view["mode"] == "live" and not view["done"]
                            else "Outcome unavailable"))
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
    metrics = [st.columns(3), st.columns(3)]
    metrics[0][0].metric("Attempt", current["attempt"])
    metrics[0][1].metric("Database", outcome)
    metrics[0][2].metric("Decisions", len(decisions))
    metrics[1][0].metric("Detections", sum(bool(event.get("detected")) for event in decisions))
    metrics[1][1].metric("Blocks", sum(event.get("outcome") == "BLOCKED" for event in decisions))
    reward = sum(reward_values) if reward_values else None
    metrics[1][2].metric("Reward", f"{reward:+.1f}" if reward is not None else "Unavailable")
    sensor_c = ("Sensor C on" if view["config"].get("sensor_c_enabled") else "Sensor C off")
    st.caption(
        f"Scenario {view['scenario']} · policy: {view['config'].get('policy', '—')} · "
        f"learning {'on' if view['config'].get('learning') else 'off'} · {sensor_c} · "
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
    markup = render_map(
            scenario=view["scenario"],
            route=view_info["route"],
            blocked_at=view_info["blocked_at"],
            selected_edge=view_info["selected_edge"],
            strategy_edge=view_info["strategy_edge"],
            tie_edge=view_info["tie_edge"],
            planned_route=view_info.get("planned_route"),
            previous_routes=view_info["previous_routes"],
            observed=view_info["observed"],
            current=view_info["current"],
            reached_database=view_info["reached_database"],
            alerts=view_info["alerts"],
            header=(current["attempt"], cursor + 1, total),
            selected_kind=view_info["selected_kind"],
            topology_id=view.get("config", {}).get("topology_id", "aae_v1"),
            sensor_c_enabled=view.get("config", {}).get("sensor_c_enabled"),
            focus_node=view.get("focus_node"),
        )
    return render_network_replay(
        markup, events, current["attempt"], current["event_index"],
        key=f"vw_network_{view.get('label', 'run')}",
    )


def _replay_details(view):
    events = view["events"]
    cursor = view["cursor"]
    current = events[cursor]
    analysis = analyse_strategy(events[: cursor + 1])
    view_info = map_view(events, current["attempt"], current["event_index"],
                         scenario=view["scenario"], changes=analysis["changes"])
    if view["mode"] == "playback" or view["done"]:
        attempts = sorted({event["attempt"] for event in events})
        selected_attempt = current["attempt"]
        chosen_attempt = st.selectbox(
            "Attempt", attempts, index=attempts.index(selected_attempt), key="vw_attempt",
        )
        if chosen_attempt != selected_attempt:
            first = next(event for event in events if event["attempt"] == chosen_attempt)
            view["cursor"] = events.index(first)
            view["playing"] = False
            st.rerun(scope="fragment")
    else:
        st.caption(f"Current attempt: {current['attempt']} · live stream")
    left, right = st.columns([1.2, 1])
    with left:
        _event_panel(current, analysis, events)
    with right:
        _strategy_panel(analysis)
    _node_inspector(view, view_info, current)


def _apply_graph_click(view):
    """Legacy component values are intentionally ignored by the replay view."""
    return None


def _event_panel(event, analysis, events):
    render_decision_inspector(events, event, analysis)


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

    topology_id = view.get("config", {}).get("topology_id", "aae_v1")
    nodes = sorted(build_network(topology_id).nodes)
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
            topology_id=topology_id,
            sensor_c_enabled=view.get("config", {}).get("sensor_c_enabled"),
            sensor_c_detect_prob=view.get("config", {}).get("sensor_c_detect_prob"),
            sensor_c_block_prob=view.get("config", {}).get("sensor_c_block_prob"),
        )
    )
