"""Event-driven investigation workspace for one recorded simulation run."""

import sys
import html
import json
from pathlib import Path

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.strategy import analyse_strategy  # noqa: E402
from src.timeline import decision_events  # noqa: E402
from webui import theme  # noqa: E402
from webui.analysis import (  # noqa: E402
    activity_series, analyze_attempt, network_metrics, outcome_counts, q_evolution_rows,
    sensor_effectiveness, sensor_gauges_html, route_diagram,
)
from webui.research_dashboard import feedback_sequence  # noqa: E402
from webui.charts import (  # noqa: E402
    attack_activity_chart, bar_chart, line_chart, grouped_hbar,
    outcome_colours, q_dumbbell_chart,
)
from webui.tokens import chart_colors  # noqa: E402
from webui import viewer  # noqa: E402
from webui.network_map import render_map  # noqa: E402
from webui.runs import summarize  # noqa: E402
from webui.sources import load_source, source_options  # noqa: E402
from webui.timeline_graph import timeline_swimlanes  # noqa: E402
from webui.replay import render_replay_map  # noqa: E402
from webui.replay_state import event_order, resolve_selection  # noqa: E402
from webui.replay_inspector import render_decision_inspector  # noqa: E402


theme.inject_theme()
st.markdown("# Timeline & Analysis")
st.caption("Review the recorded attack in order. An attempted move is not shown as entered unless its event allowed movement.")

def _replay_state_key(source_key):
    return f"tl_replay_state::{source_key}"


options = source_options(session_runs=viewer.session_run_sources())
if not options:
    theme.empty_state(
        "No recorded events yet",
        "Run and save a simulation, or open an existing experiment source.",
        "python -m src.run_experiments --topology aae_v3_r2 --seeds 42",
    )
    theme.footer()
    st.stop()

pending_navigation = st.session_state.pop("tl_pending_navigation", None)
if pending_navigation:
    available_keys = {item["key"] for item in options}
    source_key = pending_navigation.get("source_key")
    if source_key in available_keys:
        selected = resolve_selection(
            next(item for item in options if item["key"] == source_key)["view"].get("events", [])
            if source_key.startswith("session:") else
            load_source(next(item for item in options if item["key"] == source_key))["events"],
            pending_navigation.get("attempt"), pending_navigation.get("event_index"),
        )
        st.session_state["tl_source"] = source_key
        st.session_state[_replay_state_key(source_key)] = selected
        st.session_state["tl_attempt"] = selected["attempt"]
        st.session_state["tl_event"] = selected["index"]
        st.session_state["tl_playing"] = False
        st.session_state["analysis_tab"] = "Attack Replay"

choice = st.selectbox(
    "Recorded run",
    [item["key"] for item in options],
    format_func=lambda key: next(item["label"] for item in options if item["key"] == key),
    key="tl_source",
)
option = next(item for item in options if item["key"] == choice)
loaded = load_source(option)
events = loaded["events"]
scenario = loaded["scenario"]
config = loaded.get("config", {})
topology_id = config.get("topology_id") or next(
    (event.get("topology_id") for event in events if event.get("topology_id")), "aae_v1"
)
summary = summarize(events)
attempts = sorted({event["attempt"] for event in events})
st.caption(loaded["badge"].title())
if config.get("session_only"):
    st.caption(loaded["note"])


def _event_index(event):
    # Composite decisions keep the index of their decision_made event.
    return event_order(event)


def _first_event_index(attempt_number):
    selected = resolve_selection(events, attempt_number)
    return selected["index"] if selected else None


def _attempt_changed(source_key):
    """Update canonical replay selection before widgets are instantiated."""
    selected_attempt = st.session_state.get("tl_attempt")
    st.session_state[_replay_state_key(source_key)] = {
        "attempt": selected_attempt,
        "index": _first_event_index(selected_attempt),
    }
    st.session_state["tl_playing"] = False
    st.session_state["tl_event"] = _first_event_index(selected_attempt)


kpis = [st.columns(3), st.columns(2)]
kpis[0][0].metric("Attempts", summary["attempts"])
kpis[0][1].metric("Decisions", summary["decisions"])
kpis[0][2].metric("Reached Database", summary["reached_database"])
kpis[1][0].metric("Blocked transitions", summary["blocked_transitions"])
kpis[1][1].metric("Policy changes recorded", analyse_strategy(events)["counts"]["preferred_action_changed"])

replay_state_key = _replay_state_key(choice)
saved_selection = st.session_state.get(replay_state_key)
saved_selection = resolve_selection(
    events,
    saved_selection.get("attempt") if isinstance(saved_selection, dict) else attempts[0],
    saved_selection.get("index") if isinstance(saved_selection, dict) else None,
)
st.session_state[replay_state_key] = saved_selection
# This widget key is synchronized before selectbox creation. Timeline and map
# events update only replay_state_key, then rerun the page to reach this point.
st.session_state["tl_attempt"] = saved_selection["attempt"]
attempt = st.selectbox(
    "Attempt", attempts, key="tl_attempt",
    on_change=_attempt_changed, args=(choice,),
)
if saved_selection["attempt"] != attempt:
    saved_selection = st.session_state[replay_state_key]
pending_workspace = st.session_state.pop("tl_pending_workspace", None)
if pending_workspace:
    st.session_state["analysis_tab"] = pending_workspace
workspace = st.segmented_control(
    "Investigation workspace",
    ["Attack Replay", "Path Analysis", "Defender Insights", "Q Evolution"],
    default="Attack Replay",
    key="analysis_tab",
    label_visibility="collapsed",
    width="stretch",
)


def _attempt_events(attempt_number):
    return [event for event in events if event.get("attempt") == attempt_number]


def _jump_to_event(attempt_number, event_index):
    source_key = st.session_state.get("tl_source")
    selected = resolve_selection(events, attempt_number, event_index)
    matching_attempt = selected["attempt"]
    st.session_state[_replay_state_key(source_key)] = selected
    # This is a Streamlit callback, so it runs before the page creates the widget.
    st.session_state["tl_attempt"] = matching_attempt
    st.session_state["tl_event"] = event_index
    st.session_state["tl_playing"] = False
    st.session_state["analysis_tab"] = "Attack Replay"


def _move_replay_event(source_key, attempt_number, indices, offset):
    current = st.session_state.get(_replay_state_key(source_key), {}).get("index")
    if current not in indices:
        current = indices[0]
    position = indices.index(current)
    selected = indices[max(0, min(len(indices) - 1, position + offset))]
    st.session_state[_replay_state_key(source_key)] = {
        "attempt": attempt_number, "index": selected,
    }
    st.session_state["tl_event"] = selected


def _reset_replay_event(source_key, attempt_number, indices):
    selected = indices[0]
    st.session_state[_replay_state_key(source_key)] = {
        "attempt": attempt_number, "index": selected,
    }
    st.session_state["tl_event"] = selected
    st.session_state["tl_playing"] = False


def _scrubber_changed(source_key, attempt_number, slider_key):
    selected = st.session_state.get(slider_key)
    st.session_state[_replay_state_key(source_key)] = {
        "attempt": attempt_number, "index": selected,
    }
    st.session_state["tl_event"] = selected
    st.session_state["tl_playing"] = False


def _render_replay():
    attempt_rows = _attempt_events(attempt)
    event_by_index = {_event_index(event): event for event in attempt_rows}
    indices = sorted(event_by_index)
    if not indices:
        theme.empty_state("No events for this attempt", "Choose another recorded attempt.")
        return
    state = st.session_state.get(replay_state_key, {})
    if state.get("attempt") != attempt or state.get("index") not in indices:
        state = {"attempt": attempt, "index": indices[0]}
        st.session_state[replay_state_key] = state
    st.session_state["tl_event"] = state["index"]
    speed_options = {"0.5×": 1.4, "1×": 0.75, "2×": 0.4}
    interval = speed_options.get(st.session_state.get("tl_speed", "1×"), 0.75)
    run_every = interval if st.session_state.get("tl_playing", False) else None

    @st.fragment(run_every=run_every, key=f"attack-replay-{choice}-{attempt}")
    def replay():
        selected_index = st.session_state.get(replay_state_key, {}).get("index", indices[0])
        if st.session_state.get("tl_playing", False):
            position = indices.index(selected_index) if selected_index in indices else 0
            if position + 1 < len(indices):
                selected_index = indices[position + 1]
                st.session_state[replay_state_key] = {"attempt": attempt, "index": selected_index}
                st.session_state["tl_event"] = selected_index
            else:
                st.session_state["tl_playing"] = False

        selected = event_by_index[selected_index]
        st.markdown("#### Attack network")
        current_view, map_selection = render_replay_map(
            events, attempt, selected_index, scenario, topology_id, config,
            changes=analyse_strategy(events)["changes"],
        )
        map_nonce_key = f"{replay_state_key}::map_nonce"
        map_nonce = map_selection.get("nonce") if isinstance(map_selection, dict) else None
        map_is_new = map_nonce is not None and map_nonce != st.session_state.get(map_nonce_key)
        if map_is_new:
            st.session_state[map_nonce_key] = map_nonce
        if map_is_new and isinstance(map_selection, dict) and map_selection.get("index") in indices and \
                map_selection.get("index") != selected_index:
            st.session_state[replay_state_key] = resolve_selection(
                events, attempt, map_selection["index"])
            st.session_state["tl_event"] = map_selection["index"]
            st.session_state.tl_playing = False
            st.rerun(scope="app")

        st.markdown("#### Attack timeline · every attempt")
        strategy_indices = {
            change.get("event_index") for change in analyse_strategy(events)["changes"]
            if change.get("kind") == "preferred_action_changed"
        }
        timeline_selection = timeline_swimlanes(
            events, attempt, selected_index,
            key=f"tl-graph-{choice}", strategy_indices=strategy_indices,
            in_progress_attempt=(attempts[-1]
                                 if config.get("session_status") == "in_progress" and attempts
                                 else None),
        )
        timeline_nonce_key = f"{replay_state_key}::timeline_nonce"
        timeline_index = timeline_selection.get("index")
        timeline_nonce = timeline_selection.get("nonce")
        timeline_is_new = timeline_nonce is not None and timeline_nonce != st.session_state.get(timeline_nonce_key)
        if timeline_is_new:
            st.session_state[timeline_nonce_key] = timeline_nonce
        target_attempt = next((value for value in attempts
                               if str(value) == str(timeline_selection.get("attempt"))), None)
        target_rows = _attempt_events(target_attempt) if target_attempt is not None else []
        target_indices = {_event_index(event) for event in target_rows}
        if timeline_is_new and timeline_index in target_indices:
            st.session_state[replay_state_key] = resolve_selection(
                events, target_attempt, timeline_index)
            st.session_state["tl_event"] = timeline_index
            st.session_state.tl_playing = False
            st.rerun(scope="app")

        st.caption(f"Selected attempt {attempt} · event {selected_index} · {selected.get('event_type', 'event').replace('_', ' ')}")
        control_cols = st.columns(6)
        if control_cols[0].button("Play", key=f"tl-play-{choice}",
                                  disabled=st.session_state.get("tl_playing", False)):
            st.session_state["tl_playing"] = True
            st.rerun(scope="app")
        if control_cols[1].button("Pause", key=f"tl-pause-{choice}",
                                  disabled=not st.session_state.get("tl_playing", False)):
            st.session_state["tl_playing"] = False
            st.rerun(scope="app")
        control_cols[2].button("Previous", key=f"tl-prev-{choice}",
                                disabled=selected_index == indices[0],
                                on_click=_move_replay_event,
                                args=(choice, attempt, indices, -1))
        control_cols[3].button("Next", key=f"tl-next-{choice}",
                                disabled=selected_index == indices[-1],
                                on_click=_move_replay_event,
                                args=(choice, attempt, indices, 1))
        control_cols[4].button("Reset", key=f"tl-reset-{choice}",
                                on_click=_reset_replay_event,
                                args=(choice, attempt, indices))
        speed = control_cols[5].selectbox("Speed", list(speed_options), key="tl_speed")
        if speed != st.session_state.get("_tl_last_speed", speed):
            st.session_state["_tl_last_speed"] = speed
            st.rerun(scope="app")
        slider_key = f"tl_scrubber::{choice}::{attempt}"
        # Scrubber state belongs to the widget; sync it before instantiation.
        st.session_state[slider_key] = selected_index
        selected_index = st.select_slider(
            "Selected event in this attempt", options=indices,
            format_func=lambda idx: f"Event #{indices.index(idx) + 1} · "
            f"{event_by_index[idx].get('event_type', 'event').replace('_', ' ')} · "
            f"{event_by_index[idx].get('from_node', event_by_index[idx].get('node', ''))} → "
            f"{event_by_index[idx].get('to_node', event_by_index[idx].get('requested_node', event_by_index[idx].get('final_node', '')))}",
            key=slider_key, on_change=_scrubber_changed,
            args=(choice, attempt, slider_key),
        )
        st.session_state[replay_state_key] = {"attempt": attempt, "index": selected_index}
        st.session_state["tl_event"] = selected_index
        selected = event_by_index[selected_index]
        render_decision_inspector(events, selected, analyse_strategy(events))

    replay()


def _render_path_analysis():
    result = analyze_attempt(events, attempt)
    final_index = max((_event_index(event) for event in _attempt_events(attempt)), default=0)
    _, map_selection = render_replay_map(
        events, attempt, final_index, scenario, topology_id, config,
        changes=result["strategy"]["changes"],
    )
    map_nonce_key = f"path-map::{choice}::{attempt}"
    map_nonce = map_selection.get("nonce") if isinstance(map_selection, dict) else None
    map_is_new = map_nonce is not None and map_nonce != st.session_state.get(map_nonce_key)
    if map_is_new:
        st.session_state[map_nonce_key] = map_nonce
    if map_is_new and isinstance(map_selection, dict) and map_selection.get("index") is not None and \
            map_selection.get("index") != final_index:
        st.session_state[replay_state_key] = resolve_selection(
            events, attempt, map_selection["index"])
        st.session_state["tl_event"] = map_selection["index"]
        st.session_state["tl_playing"] = False
        st.session_state["tl_pending_workspace"] = "Attack Replay"
        st.rerun()
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Final position", result["current_node"])
    c2.metric("Database reached", "Yes" if result["reached_database"] else "No")
    c3.metric("Revisits · blocked probes", f"{len(result['route']) - len(set(result['route']))} · {len(result['blocked'])}")
    c4.metric("Repeated edges", sum(max(0, row["attempts"] - 1) for row in result["edges"]))
    c5.metric("Recorded route changes", len(result["strategy"].get("route_changes", [])))
    route_changes = result["strategy"].get("route_changes", [])
    if route_changes:
        st.markdown("#### Route choices across attempts")
        route_change_frame = pd.DataFrame(route_changes).assign(
            transition=lambda frame: frame.apply(
                lambda row: f"Attempt {row['attempt']} · "
                f"{str(row['from_choice']).replace('_', ' ').title()} → "
                f"{str(row['to_choice']).replace('_', ' ').title()}", axis=1
            ),
            evidence_kind=lambda frame: frame["kind"].map({
                "learned": "Learned preference",
                "tie_break": "Tie-break / not learned",
            }).fillna("Recorded choice change"),
            change_count=1,
        )
        st.altair_chart(grouped_hbar(
            route_change_frame, "transition", "evidence_kind", "change_count",
            {"Learned preference": chart_colors()[0],
             "Tie-break / not learned": chart_colors()[1],
             "Recorded choice change": chart_colors()[2]},
            "Recorded first-choice changes between attempts",
            "Recorded route transition", "Recorded changes", value_format=".0f",
        ), width="stretch")
        st.caption("Source: first choice point recorded per attempt; a different choice is labeled learned only when the log records a unique preferred action. This summarizes cross-attempt choice changes, not every within-attempt movement.")
    st.markdown("#### Recorded route")
    st.markdown(route_diagram(result), unsafe_allow_html=True)
    st.caption("Only transitions recorded as allowed appear in the route. Blocked requests remain separate and do not count as entries.")

    if result["blocked"]:
        st.markdown("#### Failed branches")
        for row in result["blocked"]:
            cols = st.columns([3, 1])
            cols[0].caption(f"{row.get('from_node')} ⇢ BLOCKED ⇢ {row.get('to_node')} · {row.get('sensor_id') or 'sensor unavailable'} · event #{_event_index(row)}")
            cols[1].button("Inspect", key=f"path-block-{row.get('event_index')}",
                           on_click=_jump_to_event, args=(attempt, _event_index(row)), width="stretch")

    node_frame, edge_frame = network_metrics(result["decisions"], topology_id, [attempt])
    left, right = st.columns(2)
    node_names = [row["node"] for row in result["nodes"]]
    with left:
        st.markdown("#### Node activity")
        selected_node = st.selectbox("Node", node_names, key="path_node")
        row = node_frame.get(selected_node, {})
        n1, n2 = st.columns(2)
        n1.metric("Successful entries", row.get("successful_entries", 0))
        n2.metric("Blocked approaches", row.get("blocked_incoming", 0))
        related = next((event for event in result["decisions"]
                        if event.get("from_node") == selected_node or event.get("to_node") == selected_node), None)
        if related:
            st.button("Replay a related event", key="path-node-evidence",
                      on_click=_jump_to_event, args=(attempt, _event_index(related)))
    with right:
        st.markdown("#### Directed edge outcomes")
        edge_options = [f"{row['from_node']} → {row['to_node']}" for row in result["edges"]]
        if edge_options:
            edge = st.selectbox("Attempted edge", edge_options, key="path_edge")
            row = result["edges"][edge_options.index(edge)]
            a, b, c = st.columns(3)
            a.metric("Tried", row["attempts"])
            b.metric("Entered", row["entered"])
            c.metric("Blocked", row["blocked"])
            st.button("Replay this edge", key="path-edge-evidence",
                      on_click=_jump_to_event, args=(attempt, row["event_indices"][0]))
        else:
            st.caption("No transition was recorded in this attempt.")
    if result["edges"]:
        st.markdown("#### Attempted transitions")
        edge_counts = pd.DataFrame(result["edges"]).assign(
            transition=lambda frame: frame["from_node"].str.replace("_", " ") + " → " + frame["to_node"].str.replace("_", " ")
        )
        edge_long = edge_counts.melt(
            id_vars="transition", value_vars=["entered", "blocked", "detected"],
            var_name="response", value_name="count",
        )
        edge_long["response"] = edge_long["response"].map({
            "entered": "Entered", "blocked": "Blocked", "detected": "Detected",
        })
        colors = chart_colors()
        st.altair_chart(grouped_hbar(
            edge_long, "transition", "response", "count",
            {name: colors[index] for index, name in enumerate(("Entered", "Detected", "Blocked"))},
            "Recorded responses by directed edge", "Attempted transition", "Recorded events",
            value_format=",.0f",
        ), width="stretch")
        st.caption("Source: selected attempt's recorded decisions. Entered, detected, and blocked counts use decision events; detection can overlap with successful entry, so those bars are not additive.")
    with st.expander("Advanced Evidence · Decision records"):
        st.dataframe(pd.DataFrame([{
            "event": row.get("event_index"), "source": row.get("from_node"),
            "requested": row.get("to_node"), "outcome": row.get("outcome"),
            "entered": bool(row.get("transition_allowed")), "sensor": row.get("sensor_id"),
            "reward": row.get("reward"), "event_id": row.get("event_id"),
        } for row in result["decisions"]]), hide_index=True, width="stretch")


def _render_defender_insights():
    scope = st.radio("Evidence scope", ["Selected attempt", "Entire recorded run"],
                     horizontal=True, key="def_scope")
    scoped = events if scope == "Entire recorded run" else _attempt_events(attempt)
    decisions = decision_events(scoped)
    if not decisions:
        theme.empty_state("No transition evidence", "This scope contains no recorded decisions.")
        return
    blocked = [e for e in decisions if e.get("outcome") == "BLOCKED"]
    detected_allowed = [e for e in decisions
                        if e.get("detected") and e.get("transition_allowed")]
    outcomes = pd.DataFrame(outcome_counts(scoped))
    attempts_in_scope = sorted({e.get("attempt") for e in scoped
                                if e.get("event_type") in ("attempt_start", "attempt_end")})
    successful_attempts = {
        e.get("attempt") for e in scoped
        if e.get("event_type") == "attempt_end" and e.get("reached_database")
    }
    node_counts, edge_counts = network_metrics(
        decisions, topology_id, attempts_in_scope, successful_attempts,
    )
    edge_rows = [{"transition": f"{a} → {b}", **counts}
                 for (a, b), counts in edge_counts.items() if counts.get("attempts", 0)]
    edges = pd.DataFrame(edge_rows)
    if not edges.empty:
        edges = edges.sort_values(["blocked", "attempts", "transition"],
                                  ascending=[False, False, True])
    sensors = sensor_effectiveness(
        decisions, topology_id, config.get("sensor_c_enabled"),
    )

    m = st.columns(3)
    m[0].metric("Recorded decisions", len(decisions))
    m[1].metric("Blocked transitions", len(blocked))
    m[2].metric("Detected · allowed", len(detected_allowed))
    st.caption(f"{scope} · {len(decisions)} recorded decisions. The x-axis below is recorded event index, not elapsed time.")

    activity = pd.DataFrame(activity_series(decisions))
    left, right = st.columns([1.35, 1])
    with left:
        st.markdown("#### Attack activity")
        if not activity.empty:
            series = ["Successful moves", "Detections", "Blocks", "Q updates"]
            colors = chart_colors()
            st.altair_chart(attack_activity_chart(
                activity, scoped, {name: colors[i] for i, name in enumerate(series)},
                "Attack progression and recorded defense events",
            ), width="stretch")
        else:
            st.caption("This evidence scope has no decision sequence to chart.")
    with right:
        st.markdown("#### Attack outcomes")
        if not outcomes.empty:
            outcomes["outcome"] = outcomes["outcome"].map(
                lambda name: name.replace("_", " ").title()
            )
            st.altair_chart(bar_chart(
                outcomes, "outcome", "attempts", {name: chart_colors()[i % len(chart_colors())]
                for i, name in enumerate(outcomes["outcome"])},
                "Recorded terminal outcomes", "Attempts", "Outcome", value_format=".0f",
            ), width="stretch")
        else:
            st.caption("No terminal outcome is recorded in this scope.")

    st.markdown("#### Sensor effectiveness")
    st.markdown(sensor_gauges_html(sensors), unsafe_allow_html=True)
    st.caption("Detection rate = detected responses ÷ decisions with that sensor recorded. Block rate = blocked responses ÷ the same denominator. N/A means no applicable observations.")

    focused = st.session_state.get("def_focused_node")
    if focused not in node_counts:
        focused = None
    exposure_map = render_map(
        scenario=scenario, topology_id=topology_id, edge_metrics=edge_counts,
        focus_node=focused, sensor_c_enabled=config.get("sensor_c_enabled"),
    )
    st.markdown("#### Simulated exposure map")
    st.markdown(exposure_map, unsafe_allow_html=True)
    st.caption("Edge color and width summarize recorded transitions; green marks allowed edges on attempts that later reached Database, amber marks detections, and red marks blocks. These are simulation observations, not verified software vulnerabilities.")

    st.markdown("#### Defense feedback → next recorded decision")
    response_rows = [
        event for event in decisions
        if event.get("outcome") in ("DETECTED", "BLOCKED") or event.get("detected")
    ]
    response_options = {
        event["decision_id"]: (
            f"Attempt {event.get('attempt')} · decision {event.get('step', '?')} · "
            f"{event.get('from_node', '?')} → {event.get('to_node', '?')} · "
            f"{event.get('outcome', 'response not recorded')}"
        )
        for event in response_rows if event.get("decision_id") is not None
    }
    if response_options:
        response_id = st.selectbox(
            "Recorded defensive response", list(response_options),
            format_func=lambda value: response_options[value],
            key="def_feedback_decision",
        )
        evidence = feedback_sequence(scoped, response_id)
        decision = evidence["decision"]
        feedback_cols = st.columns(4)
        feedback_cols[0].metric(
            "Attempted edge",
            f"{decision.get('from_node', '?')} → {decision.get('to_node', '?')}",
        )
        feedback_cols[1].metric("Recorded response", decision.get("outcome") or "Not recorded")
        position = decision.get("current_node_after") or (
            decision.get("from_node") if not decision.get("transition_allowed")
            else decision.get("to_node")
        )
        feedback_cols[2].metric("Attacker position", position or "Not recorded")
        feedback_cols[3].metric(
            "Reward / Q after",
            f"{decision.get('reward', '—')} / "
            f"{decision.get('q_after') if decision.get('q_after') is not None else 'not recorded'}",
        )
        following = evidence["next_decision"]
        if following is None:
            st.caption("No later decision was recorded in this evidence scope.")
        elif evidence["next_relation"] == "same_attempt":
            st.caption(
                f"Same-attempt continuation: attempt {following.get('attempt')}, "
                f"decision {following.get('step', '?')} · "
                f"{following.get('from_node', '?')} → {following.get('to_node', '?')}."
            )
        else:
            st.caption(
                f"No later decision appears in the same attempt. The next chronological "
                f"record belongs to attempt {following.get('attempt')}; this order alone "
                "does not establish a causal effect across attempts."
            )
        st.button(
            "Inspect this decision in Attack Replay",
            key="def-feedback-replay",
            on_click=_jump_to_event,
            args=(decision["attempt"], _event_index(decision)),
        )
    else:
        st.caption("No recorded detection or block appears in this evidence scope.")

    st.markdown("#### Network node cards")
    node_list = sorted(node_counts)
    cols = st.columns(3)
    for index, node in enumerate(node_list):
        counts = node_counts[node]
        label = (f"{node.replace('_', ' ').title()}\n"
                 f"Visits {counts.get('visits', 0)} · entered {counts.get('successful_entries', 0)}\n"
                 f"Detected {counts.get('detected', 0)} · blocked in {counts.get('blocked_incoming', 0)}")
        with cols[index % 3]:
            if st.button(label, key=f"def-node-{node}", type="primary" if node == focused else "secondary",
                         width="stretch"):
                st.session_state["def_focused_node"] = node
                st.rerun()

    st.markdown("#### Defense response feed")
    feed_events = [event for event in scoped if event.get("event_type") in {
        "attempt_start", "decision_made", "decision", "defense_responded",
        "q_updated", "q_update_skipped", "attempt_end",
    }]
    def touches_focus(event):
        if focused is None:
            return True
        state_node = (event.get("state") or {}).get("node")
        return focused in (
            event.get("from_node"), event.get("to_node"),
            event.get("requested_node"), event.get("current_node_after"),
            event.get("node"), event.get("action"), state_node,
        )
    feed_events = [event for event in feed_events if touches_focus(event)]
    if focused:
        st.caption(f"Showing recorded phases touching {focused.replace('_', ' ')}.")
    feed_rows = []
    feed_labels = {
        "attempt_start": "Attempt started", "decision_made": "Transition selected",
        "decision": "Transition response", "defense_responded": "Sensor response",
        "q_updated": "Q value updated", "q_update_skipped": "Q update skipped",
        "attempt_end": "Attempt finished",
    }
    def feed_class(event):
        if event.get("event_type") == "q_updated":
            return "q-update"
        if event.get("outcome") == "BLOCKED":
            return "blocked"
        if event.get("detected") or event.get("outcome") == "DETECTED":
            return "detected"
        if event.get("event_type") == "attempt_end" and event.get("reached_database"):
            return "success"
        if event.get("event_type") in ("decision_made", "decision", "defense_responded"):
            return "movement"
        return ""
    for event in sorted(feed_events, key=_event_index, reverse=True)[:12]:
        kind = feed_class(event)
        phase_label = feed_labels.get(event.get("event_type"), "Recorded event")
        outcome = event.get("outcome") or (
            "Database reached" if event.get("reached_database") else
            event.get("terminal_reason", "not recorded") if event.get("event_type") == "attempt_end" else
            "not recorded"
        )
        source_node = event.get("from_node", (event.get("state") or {}).get("node", "?"))
        target_node = event.get("to_node", event.get("requested_node", event.get("action", "?")))
        edge = f"{source_node} → {target_node}"
        detail = event.get("q_before")
        detail = (f"Q {detail} → {event.get('q_after')}" if detail is not None
                  and event.get("q_after") is not None else
                  f"reward {event.get('reward')}" if event.get("reward") is not None else
                  "")
        feed_rows.append(
            f'<div class="aae-feed-row"><i class="aae-feed-dot {kind}"></i>'
            f'<span>#{_event_index(event)} · {html.escape(phase_label)} · {html.escape(edge)} · '
            f'{html.escape(str(outcome))}'
            f'{" · " + html.escape(str(event.get("sensor_id"))) if event.get("sensor_id") else ""}</span>'
            f'<small>{html.escape(str(detail))}</small></div>'
        )
    st.markdown('<div class="aae-feed">' + "".join(feed_rows) + '</div>', unsafe_allow_html=True)
    event_choices = sorted(feed_events, key=_event_index)
    if event_choices:
        selected_feed = st.selectbox(
            "Replay feed entry",
            [_event_index(event) for event in event_choices],
            format_func=lambda idx: next((f"Event #{idx} · {e.get('from_node')} → {e.get('to_node')} · {e.get('outcome')}"
                                          for e in event_choices if _event_index(e) == idx), str(idx)),
            key="def_feed_event",
        )
        st.button("Open selected evidence in Attack Replay", key="def-open-feed",
                  on_click=_jump_to_event,
                  args=(next(e["attempt"] for e in event_choices if _event_index(e) == selected_feed), selected_feed))

    if not edges.empty:
        findings = []
        for edge in sorted({(e.get("from_node"), e.get("to_node")) for e in blocked}):
            evidence = next(e for e in blocked if (e.get("from_node"), e.get("to_node")) == edge)
            findings.append(("Repeatedly blocked route" if sum(
                (e.get("from_node"), e.get("to_node")) == edge for e in blocked
            ) > 1 else "Blocked transition", evidence))
        if detected_allowed:
            findings.append(("Detection did not block movement", detected_allowed[0]))
        if findings:
            st.markdown("#### Evidence-linked findings")
            for index, (title, evidence) in enumerate(findings[:3]):
                cols = st.columns([3, 1])
                cols[0].caption(
                    f"{title} · {evidence.get('from_node')} → {evidence.get('to_node')} · "
                    f"attempt {evidence.get('attempt')} · event #{_event_index(evidence)} · "
                    f"{evidence.get('event_id') or 'event ID not recorded'}"
                )
                cols[1].button("Inspect", key=f"def-finding-{index}",
                               on_click=_jump_to_event,
                               args=(evidence["attempt"], _event_index(evidence)), width="stretch")

    with st.expander("Advanced Evidence · Edge-level values"):
        if edges.empty:
            st.caption("No directed transition attempts were recorded.")
        else:
            st.dataframe(edges, hide_index=True, width="stretch")


def _render_q_evolution():
    scope = st.radio("Learning history", ["Selected attempt", "Entire recorded run"],
                     horizontal=True, key="qev_scope")
    rows = q_evolution_rows(events, attempt if scope == "Selected attempt" else None)
    available = [row for row in rows if row.get("q_values_before") or row.get("q_after") is not None]
    strategy = analyse_strategy(events)
    changes = [row for row in strategy["changes"]
               if scope == "Entire recorded run" or row.get("attempt") == attempt]
    updates = [row for row in available if row.get("q_after") is not None]
    preferred_changes = [row for row in changes if row.get("kind") == "preferred_action_changed"]
    ties = [row for row in changes if row.get("kind") == "tie_break_change"]
    c = st.columns(3)
    c[0].metric("Q updates", len(updates))
    c[1].metric("Recorded greedy changes", len(preferred_changes))
    c[2].metric("Random tie-break changes", len(ties))
    blocked_with_q = sum(
        row.get("outcome") == "BLOCKED" and row.get("q_after") is not None
        for row in available
    )
    explored = [
        row.get("is_exploration") for row in rows
        if row.get("is_exploration") is not None
    ]
    extra = st.columns(2)
    extra[0].metric("Blocked decisions followed by Q update", blocked_with_q)
    extra[1].metric(
        "Recorded exploratory actions",
        "Not recorded" if not explored else sum(bool(value) for value in explored),
    )
    st.caption("A Q-value update is not itself a policy change. Only recorded, comparable state evidence is counted as a greedy change.")
    if not available:
        theme.empty_state("No Q-value history in this source", "This run did not record Q-values for its decisions.")
        return

    states = {}
    for row in available:
        state = row.get("state") or {"node": row.get("from_node")}
        signature = json.dumps(state, sort_keys=True, default=str)
        label_parts = []
        for key in ("scenario", "node", "defense_mode", "progress_steps", "previous_outcome", "steps"):
            value = state.get(key)
            if value is None:
                continue
            if key in ("scenario", "node"):
                value = str(value).replace("_", " ").title()
            elif key == "previous_outcome":
                value = str(value).replace("_", " ").title()
            label_parts.append(str(value))
        label = " · ".join(label_parts)
        states[signature] = label or "Recorded state"
    selected_state = st.selectbox(
        "Recorded state", list(states), format_func=lambda key: states[key], key="qev_state",
    )
    state_rows = [row for row in available
                  if json.dumps(row.get("state") or {"node": row.get("from_node")},
                                sort_keys=True, default=str) == selected_state]
    chart_rows = []
    for row in state_rows:
        for action, value in row.get("q_values_before", {}).items():
            chart_rows.append({"event_index": row["event_index"], "series": f"{action.replace('_', ' ').title()} · before", "q_value": value})
        if row.get("action") and row.get("q_after") is not None:
            chart_rows.append({"event_index": row["event_index"], "series": f"{row['action'].replace('_', ' ').title()} · after", "q_value": row["q_after"]})
    frame = pd.DataFrame(chart_rows)
    if not frame.empty:
        names = list(dict.fromkeys(frame["series"]))
        colors = chart_colors()
        st.altair_chart(line_chart(
            frame, "event_index", "q_value", "series",
            {name: colors[index % len(colors)] for index, name in enumerate(names)},
            "Recorded Q values for this exact state", "Recorded event index", "Q value",
        ), width="stretch")
        st.caption("Source: selected recorded state in the event log · each point uses a logged Q value; after points appear only when a Q update is recorded. The x-axis is event order, not elapsed time.")

    paired = [row for row in state_rows
              if row.get("q_before") is not None and row.get("q_after") is not None]
    if paired:
        visible_pairs = paired[-40:]
        paired_frame = pd.DataFrame(visible_pairs)
        paired_frame["action_label"] = paired_frame["action"].astype(str).str.replace("_", " ").str.title()
        st.markdown("#### Q update before and after")
        st.altair_chart(q_dumbbell_chart(paired_frame), width="stretch")
        st.caption(f"Source: {len(paired):,} recorded Q updates for this exact state · showing the latest {len(visible_pairs):,}; each segment connects the same action before and after one logged update. Original action IDs are available in tooltips.")

    if updates:
        delta_rows = [{
            "event_index": row["event_index"],
            "series": row.get("outcome") or "Not recorded",
            "delta": row["q_after"] - row["q_before"],
        } for row in updates if row.get("q_before") is not None]
        if delta_rows:
            st.markdown("#### Q feedback after transitions")
            delta = pd.DataFrame(delta_rows)
            st.altair_chart(line_chart(
                delta, "event_index", "delta", "series", outcome_colours(),
                "Recorded selected-action Q change", "Recorded event index", "Q after − Q before",
            ), width="stretch")

    route_changes = strategy.get("route_changes", [])
    route_changes = [row for row in route_changes
                     if scope == "Entire recorded run" or row.get("attempt") == attempt]
    if route_changes:
        route_frame = pd.DataFrame(route_changes)
        counts = route_frame.groupby("attempt", as_index=False).size().rename(columns={"size": "changes"})
        st.altair_chart(bar_chart(
            counts, "attempt", "changes", {name: chart_colors()[2] for name in counts["attempt"]},
            "Recorded route changes between attempts", "Route changes", "Attempt", value_format=".0f",
        ), width="stretch")
    if changes:
        first = next((e for e in events if e.get("event_index") == changes[0]["event_index"]), None)
        if first:
            st.button("Replay first recorded preference change", key="qev-jump-change",
                      on_click=_jump_to_event, args=(first["attempt"], _event_index(first)))
    else:
        st.info("No comparable-state greedy preference or chosen-action change was recorded in this scope.")
    with st.expander("Advanced Evidence · Q update records"):
        st.dataframe(pd.DataFrame([{
            "event": row["event_index"], "attempt": row["attempt"], "event_id": row.get("event_id"),
            "action": row["action"], "outcome": row["outcome"], "reward": row["reward"],
            "Q before": row["q_before"], "Q after": row["q_after"],
            "greedy before": row["greedy_before"], "greedy after": row["greedy_after"],
            "preference changed": row["preference_changed"],
        } for row in state_rows]), hide_index=True, width="stretch")


if workspace == "Attack Replay":
    _render_replay()
elif workspace == "Path Analysis":
    _render_path_analysis()
elif workspace == "Defender Insights":
    _render_defender_insights()
else:
    _render_q_evolution()

theme.footer()
