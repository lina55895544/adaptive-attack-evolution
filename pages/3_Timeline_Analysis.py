"""Timeline & Analysis: reconstruct recorded events and see what they show.

Every view on this page reads the same event list as the map. Selecting an
event highlights its node, edge, defense outcome and Q-value update.
"""

import html
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.scenarios import get_scenario  # noqa: E402
from src.strategy import CRITERION, analyse_strategy  # noqa: E402
from src.timeline import describe, filter_events, q_update_check, search_events  # noqa: E402
from src.network_model import build_network  # noqa: E402
from webui import theme  # noqa: E402
from webui.network_map import render_map  # noqa: E402
from webui.timeline_graph import inspector_pairs, timeline_graph  # noqa: E402
from webui.charts import grouped_bar  # noqa: E402
from webui.tokens import PALETTE  # noqa: E402
from webui.runs import map_view, summarize  # noqa: E402
from webui.sources import load_source, source_options  # noqa: E402

MAX_ROWS = 400
SELECT_KEY = "tl_event"

theme.inject_theme()
theme.hero(
    "TIMELINE & ANALYSIS",
    "What happened, attempt by attempt",
    "Each attempt is a track of recorded events. Select a marker to highlight its node and "
    "transition on the map, and to read its defense outcome and Q-value update.",
)
theme.toc([("source", "Source"), ("timeline", "Timeline"), ("compare", "Compare attempts"),
           ("defense", "Defense"), ("learning", "Learning")])

# ───────────────────────── Source ─────────────────────────

theme.section("source", "SOURCE", "Choose recorded events")
options = source_options()
if not options:
    theme.empty_state(
        "No recorded events yet",
        "Run a simulation and save it on the Simulation page, or generate the experiment outputs.",
        "python -m src.run_experiments --seeds 42",
    )
    theme.footer()
    st.stop()

choice = st.selectbox(
    "Recorded source",
    [o["key"] for o in options],
    format_func=lambda key: next(o["label"] for o in options if o["key"] == key),
    key="tl_source",
)
option = next(o for o in options if o["key"] == choice)
loaded = load_source(option)
events = loaded["events"]
scenario = loaded["scenario"]
theme.show_badge(loaded["badge"], loaded["note"])

summary = summarize(events)
analysis = analyse_strategy(events)
m1, m2, m3, m4 = st.columns(4)
m1.metric("Attempts", summary["attempts"])
m2.metric("Reached database", summary["reached_database"])
m3.metric("Blocked attempts", summary["blocked_attempts"])
m4.metric("Route changes", len(analysis["route_changes"]))

attempts_all = sorted({e["attempt"] for e in events})
# ───────────────────────── Timeline ─────────────────────────

theme.section("timeline", "TIMELINE", "Attempts as tracks, events as markers")
theme.note(
    "Each row is one attempt. Markers are the recorded events in order. Click a marker, a "
    "row label, or use the arrow keys. The inspector and the network map follow the same event.",
    "cyan",
)

DEFAULT_OUTCOMES = ["NOT_DETECTED", "DETECTED", "BLOCKED"]
DEFAULT_TYPES = ["attempt_start", "decision", "attempt_end"]
st.session_state.setdefault("tl_attempts", attempts_all[:5])
st.session_state.setdefault("tl_outcomes", list(DEFAULT_OUTCOMES))
st.session_state.setdefault("tl_types", list(DEFAULT_TYPES))


def reset_filters():
    st.session_state["tl_attempts"] = attempts_all[:5]
    st.session_state["tl_outcomes"] = list(DEFAULT_OUTCOMES)
    st.session_state["tl_types"] = list(DEFAULT_TYPES)
    st.session_state["tl_search"] = ""


def go(where):
    """First, Previous, Next or Last, within the filtered sequence only."""
    shown = st.session_state.get("tl_row_index", [])
    if not shown:
        return
    current = st.session_state.get(SELECT_KEY, shown[0])
    position = shown.index(current) if current in shown else 0
    if where == "first":
        target = 0
    elif where == "last":
        target = len(shown) - 1
    else:
        target = min(len(shown) - 1, max(0, position + where))
    st.session_state[SELECT_KEY] = shown[target]


f1, f2, f3 = st.columns(3)
f1.multiselect("Attempts", attempts_all, key="tl_attempts")
f2.multiselect("Defense outcome", ["NOT_DETECTED", "DETECTED", "BLOCKED"], key="tl_outcomes")
f3.multiselect("Event type", ["attempt_start", "decision", "attempt_end"], key="tl_types")
f4, f5 = st.columns([4, 1])
f4.text_input("Search", key="tl_search", placeholder="Node, attempt, outcome or text",
              help="Matches the recorded description, attempt number, node names, outcome and terminal reason.")
f5.button("Clear filters", on_click=reset_filters, key="tl_reset", width="stretch")

visible = search_events(
    filter_events(
        events,
        attempts=set(st.session_state.get("tl_attempts") or []),
        outcomes=set(st.session_state.get("tl_outcomes") or []),
        event_types=set(st.session_state.get("tl_types") or []),
    ),
    st.session_state.get("tl_search", ""),
)
st.session_state["tl_row_index"] = [e["event_index"] for e in visible]
st.caption(
    f"{len(visible)} of {len(events)} recorded events match the filters · "
    f"{len({e['attempt'] for e in visible})} attempts shown"
)

if not visible:
    theme.empty_state("No events match the filters",
                      "Widen the attempt, outcome or type filters, or clear the search.")
else:
    indices = [e["event_index"] for e in visible]
    if SELECT_KEY not in st.session_state or st.session_state[SELECT_KEY] not in indices:
        st.session_state[SELECT_KEY] = indices[0]

    # A click in the graph arrives as the component's value. Apply it once (by its nonce)
    # before the graph is drawn, so the highlight and the inspector agree on this run.
    clicked = st.session_state.get("tl_graph")
    if clicked and clicked.get("nonce") != st.session_state.get("tl_graph_nonce"):
        st.session_state["tl_graph_nonce"] = clicked.get("nonce")
        if clicked.get("index") in indices:
            st.session_state[SELECT_KEY] = clicked["index"]

    timeline_graph(events, visible, selected=st.session_state[SELECT_KEY], key="tl_graph")

    nav = st.columns([1, 1, 1, 1, 4])
    nav[0].button("First", on_click=go, args=("first",), key="tl_first", width="stretch")
    nav[1].button("Previous", on_click=go, args=(-1,), key="tl_prev", width="stretch")
    nav[2].button("Next", on_click=go, args=(1,), key="tl_next", width="stretch")
    nav[3].button("Last", on_click=go, args=("last",), key="tl_last", width="stretch")
    selected_index = nav[4].selectbox(
        "Selected event",
        indices,
        format_func=lambda i: f"#{i + 1} · {describe(next(e for e in events if e['event_index'] == i))}",
        key=SELECT_KEY,
    )
    position = indices.index(selected_index) + 1
    st.caption(f"Event {position} of {len(indices)} in this filtered sequence · "
               f"event {selected_index + 1} of {len(events)} recorded")

    event = next(e for e in events if e["event_index"] == selected_index)
    attempt = event["attempt"]
    view = map_view(events, attempt, selected_index)

    theme.show_map(render_map(
        scenario=scenario,
        route=view["route"],
        blocked_at=view["blocked_at"],
        selected_edge=view["selected_edge"],
        strategy_edge=view["strategy_edge"],
        previous_routes=view["previous_routes"],
        observed=view["observed"],
        current=view["current"],
        reached_database=view["reached_database"],
        alerts=view["alerts"],
        ))
    st.write("")
    right = st.container()
    with right:
        theme.inspector_header(event)
        theme.kv_grid(inspector_pairs(event))
        if event["event_type"] == "decision":
            if event.get("q_values_before"):
                st.caption("Q-values before the decision")
                st.json({k: round(v, 4) for k, v in event["q_values_before"].items()}, expanded=False)
            check = q_update_check(event)
            if check is None:
                st.caption("No Q-value update: this source does not learn.")
            elif not check["checkable"]:
                st.caption(
                    "Q-value update recorded, but this source does not store the future value, "
                    "so the update cannot be recomputed from it."
                )
            else:
                st.latex(rf"Q_{{\text{{new}}}} = Q + \alpha\,[\,r + \gamma\,\max Q(s',a') - Q\,]")
                st.caption(
                    f"Q = {check['old']:.4f}, r = {check['reward']:+.1f}, γ = {check['gamma']}, "
                    f"max Q(s′,a′) = {check['future_q']:.4f}, α = {check['alpha']}. "
                    f"Recorded Q after = {check['recorded']:.4f}; recomputed = {check['recomputed']:.4f}."
                )
                if check["matches"]:
                    st.success("The recorded update matches the update rule.")
                else:
                    st.error("The recorded update does not match the update rule. Inspect this event.")

# ───────────────────────── Compare attempts ─────────────────────────

theme.section("compare", "COMPARE ATTEMPTS", "Two recorded attempts side by side")
if len(attempts_all) < 2:
    st.info("Comparison needs at least two attempts in this source.")
else:
    c1, c2 = st.columns(2)
    first = c1.selectbox("Attempt A", attempts_all, index=0, key="cmp_a")
    second = c2.selectbox("Attempt B", attempts_all, index=min(1, len(attempts_all) - 1), key="cmp_b")

    def attempt_last_index(attempt):
        return max(e["event_index"] for e in events if e["attempt"] == attempt)

    left, right = st.columns(2)
    for col, attempt in ((left, first), (right, second)):
        with col:
            v = map_view(events, attempt, attempt_last_index(attempt))
            st.caption(f"Attempt {attempt}: " + (
                "blocked at " + v["blocked_at"] if v["blocked_at"]
                else ("reached the database" if v["reached_database"] else "ended elsewhere")
            ))
            theme.show_map(render_map(
                    scenario=scenario,
                    route=v["route"],
                    blocked_at=v["blocked_at"],
                    selected_edge=None,
                    strategy_edge=None,
                    previous_routes=[],
                    observed=None,
                    current=v["current"],
                    reached_database=v["reached_database"],
                    alerts=v["alerts"],
                ),
                height=420,
            )

    def route_of(attempt):
        v = map_view(events, attempt, attempt_last_index(attempt))
        return v["route"]

    ra, rb = route_of(first), route_of(second)
    diverge = next((i for i, (x, y) in enumerate(zip(ra, rb)) if x != y), None)
    if ra == rb:
        st.write("The two attempts followed the same recorded nodes.")
    else:
        st.write(
            f"Attempt {first}: {' → '.join(ra)}  ·  Attempt {second}: {' → '.join(rb)}"
            + (f". They first diverge after {ra[diverge - 1]}." if diverge else ".")
        )

# ───────────────────────── Defense ─────────────────────────

theme.section("defense", "DEFENSE", "Configured probabilities and recorded outcomes")
theme.show_badge(
    "CONCEPTUAL",
    "Configured values come from src/scenarios.py. Observed counts come only from this source.",
)
scenario_def = get_scenario(scenario)
graph = build_network()
guarded = [n for n in graph.nodes if graph.nodes[n].get("sensor")]
decisions = [e for e in events if e["event_type"] == "decision"]
rows = []
for node in sorted(guarded):
    sensor = graph.nodes[node]["sensor"]
    profile = scenario_def.sensors[sensor]
    into = [e for e in decisions if e["to_node"] == node]
    detected = sum(1 for e in into if e["outcome"] in ("DETECTED", "BLOCKED"))
    blocked = sum(1 for e in into if e["outcome"] == "BLOCKED")
    rows.append({
        "sensor": sensor,
        "guards node": node,
        "configured P(detected)": profile.detect_prob,
        "configured P(blocked | detected)": profile.block_prob,
        "observed transitions into node": len(into),
        "observed detected": detected,
        "observed blocked": blocked,
        "observed detection rate": (f"{detected / len(into):.2f}" if into else "no data"),
    })
sensor_points = []
for r in rows:
    label = f"{r['sensor']} · {r['guards node']}"
    n = r["observed transitions into node"]
    sensor_points.append({"sensor": label, "series": "Configured P(detected)",
                          "value": r["configured P(detected)"], "n": n})
    if n:
        sensor_points.append({"sensor": label, "series": "Observed detection rate",
                              "value": r["observed detected"] / n, "n": n})
st.altair_chart(grouped_bar(
    pd.DataFrame(sensor_points), "sensor", "series", "value",
    {"Configured P(detected)": PALETTE["inactive"], "Observed detection rate": PALETTE["secondary"]},
    f"Configured probability and observed detection rate · {scenario}",
    "guarded node", "probability", tooltip_extra=("n",), height=280,
), width="stretch")
st.caption(
    "Grey bars are the model's configured P(detected) for this scenario. Cyan bars are the observed "
    "share of recorded transitions into the node that were DETECTED or BLOCKED. A guarded node with no "
    "observed transition has no cyan bar. With few transitions, observed rates vary a lot. "
    "n is the number of recorded transitions into the node."
)
with st.expander("Numbers behind the chart"):
    st.dataframe(pd.DataFrame(rows), hide_index=True)
if scenario_def.detection_boost > 0:
    st.caption(
        f"This scenario raises P(detected) by {scenario_def.detection_boost} after the first detection "
        "in an attempt, so observed rates can exceed the configured value."
    )

# ───────────────────────── Learning ─────────────────────────

theme.section("learning", "LEARNING", "Strategy changes, not just Q-value updates")
st.caption(
    "A Q-value update is not a strategy change. A change is counted only when the recorded "
    "preferred action at a comparable state changes and the new preferred action is taken."
)
counts = analysis["counts"]
c1, c2, c3 = st.columns(3)
c1.metric("Preferred-action changes", counts["preferred_action_changed"])
c2.metric("Tie-break changes (not learned)", counts["tie_break_change"])
c3.metric("Q-value updates", counts["value_updates"])

if analysis["route_changes"]:
    theme.record_list(
        analysis["route_changes"],
        header=lambda r: f"Attempt {r['attempt']} · route changed from {r['from_choice']} to {r['to_choice']}",
        pairs=lambda r: [
            ("From", r["from_choice"]),
            ("To", r["to_choice"]),
            ("Preferred", r["preferred"]),
            ("Kind", "learned" if r["learned"] else "tie-break"),
            ("Tie at this choice", "yes" if r["is_tie"] else "no"),
            ("Tie before", "yes" if r["previous_is_tie"] else "no"),
        ],
        tone="amber",
    )
else:
    theme.empty_state(
        "No route change between consecutive attempts",
        "The route stayed the same across attempts, so no route change is reported.",
    )
if analysis["changes"]:
    st.markdown("**Preferred-action and tie-break changes at comparable states**")
    theme.record_list(
        analysis["changes"],
        header=lambda r: f"Attempt {r['attempt']} · node {r['node']} · {r['kind'].replace('_', ' ')}",
        pairs=lambda r: [
            ("Previous choice", r["previous_choice"]),
            ("Choice", r["choice"]),
            ("Previous preferred", r["previous_preferred"]),
            ("Preferred", r["preferred"]),
        ],
        tone="secondary",
    )
    with st.expander("Records as a table"):
        st.dataframe(pd.DataFrame(analysis["changes"])[[
            "attempt", "node", "kind", "previous_choice", "choice", "previous_preferred", "preferred",
        ]], hide_index=True)
if analysis["route_changes"]:
    with st.expander("Route changes as a table"):
        st.dataframe(pd.DataFrame(analysis["route_changes"]), hide_index=True)
with st.expander("Criterion"):
    for key, text in CRITERION.items():
        st.markdown(f"- `{key}`: {text}")

theme.footer()
