"""Network Map: the real topology, with states taken from recorded events."""

import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.scenarios import ALL_SCENARIOS  # noqa: E402
from webui import theme  # noqa: E402
from webui.network_map import EDGE_STATE_LABEL, NODE_STATE_LABEL, render_map  # noqa: E402
from webui.runs import map_view  # noqa: E402
from src.timeline import describe  # noqa: E402
from webui.sources import load_source, source_options  # noqa: E402

theme.inject_theme()
theme.hero(
    "NETWORK MAP",
    "The simulated network and what happened on it",
    "Nodes and edges come from the network model in the code. Route and node states come "
    "from recorded events, so the map shows only transitions that the engine produced.",
)
theme.toc([("structure", "Structure"), ("path", "Recorded path"), ("legend", "Legend")])

theme.section("structure", "STRUCTURE", "Topology and sensors")
theme.show_badge(
    "CONCEPTUAL",
    "Structure from src/network_model.py. Sensor probabilities from src/scenarios.py.",
)
scenario_names = list(ALL_SCENARIOS)
scenario = st.selectbox(
    "Scenario for sensor probabilities",
    scenario_names,
    index=scenario_names.index("a_strong_b_weak"),
    key="map_scenario",
    format_func=lambda name: f"{name} ({ALL_SCENARIOS[name].split})",
)

options = source_options()
st.session_state.setdefault("map_source", "none")
choices = {"none": "No recorded path (structure only)"}
choices.update({opt["key"]: opt["label"] for opt in options})
from webui import viewer  # noqa: E402

live = viewer._view()
if live and live.get("events"):
    choices = {"live": "Live run from the Simulation page (its current event)", **choices}
source_key = st.selectbox(
    "Recorded events to show on the map",
    list(choices),
    format_func=lambda key: choices[key],
    key="map_source",
    help="Saved live runs and historical experiment logs. Choosing none shows only the structure.",
)

theme.section("path", "RECORDED PATH", "One attempt, one event at a time")

if source_key == "none":
    theme.show_map(render_map(scenario=scenario), height=520)
    theme.note(
        "No path is drawn. Pick a recorded run or historical attempt log above to see its path.",
        "cyan",
    )
elif source_key == "live":
    live_events = live["events"]
    cursor = live["cursor"]
    if cursor < 0 or not live_events:
        theme.empty_state("No event yet", "Start the run on the Simulation page to see its first event.")
    else:
        theme.show_badge("LIVE ENGINE", "Shows the event the Simulation page is on. Play or Step there to move it.")
        event = live_events[cursor]
        view = map_view(live_events, event["attempt"], cursor)
        st.caption(f"{viewer.run_status(live)} · event {cursor + 1} of {len(live_events)} computed")
        theme.show_map(render_map(
            scenario=live["config"]["scenario"],
            route=view["route"],
            blocked_at=view["blocked_at"],
            selected_edge=view["selected_edge"],
            strategy_edge=view["strategy_edge"],
            previous_routes=view["previous_routes"],
            observed=view["observed"],
            current=view["current"],
            reached_database=view["reached_database"],
            alerts=view["alerts"],
        ), height=520)
        st.write(describe(event))

else:
    option = next(opt for opt in options if opt["key"] == source_key)
    loaded = load_source(option)
    events = loaded["events"]
    attempts = sorted({e["attempt"] for e in events})
    decisions = [e for e in events if e["event_type"] == "decision"]

    if not decisions:
        theme.empty_state("No decisions recorded", "This source has no transitions to show.")
    else:
        theme.show_badge(loaded["badge"], loaded["note"])
        c1, c2 = st.columns([1, 2])
        attempt = c1.selectbox("Attempt", attempts, key="map_attempt")
        attempt_events = [e for e in events if e["attempt"] == attempt and e["event_type"] == "decision"]
        if not attempt_events:
            st.info("This attempt has no recorded transitions.")
        else:
            labels = {
                e["event_index"]: f"step {e['step']}: {e['from_node']} → {e['to_node']} ({e['outcome']})"
                for e in attempt_events
            }
            picked = c2.selectbox(
                "Event (the map shows the state after it)",
                list(labels),
                index=len(labels) - 1,
                format_func=lambda index: labels[index],
                key="map_event",
            )
            view = map_view(events, attempt, picked)
            theme.show_map(render_map(
                    scenario=loaded["scenario"],
                    route=view["route"],
                    blocked_at=view["blocked_at"],
                    selected_edge=view["selected_edge"],
                    strategy_edge=view["strategy_edge"],
                    previous_routes=view["previous_routes"],
                    observed=view["observed"],
                    current=view["current"],
                    reached_database=view["reached_database"],
                    alerts=view["alerts"],
                ),
                height=520,
            )
            final = "blocked" if view["blocked_at"] else (
                "reached the database" if view["reached_database"] else "in progress or ended elsewhere"
            )
            st.write(
                f"Route so far: {' → '.join(view['route'])}. "
                f"Attempt {attempt} is {final} at this event."
            )
            if view["strategy_edge"]:
                st.caption("Amber: the chosen transition is a recorded strategy change.")

theme.section("legend", "LEGEND", "What the colours mean")
legend_rows = [
    ("Node: visited", "Cyan border", "A node reached on the route shown so far."),
    ("Node: current", "Bright cyan border", "The node where the selected event happens."),
    ("Node: blocked target", "Coral border", "A BLOCKED transition was attempted into it. The move did not happen."),
    ("Node: destination reached", "Green border", "The attempt arrived at the database."),
    ("Edge: traversed", "Solid cyan", "Used in the attempt shown."),
    ("Edge: blocked", "Dashed coral", "The transition the defense stopped."),
    ("Edge: earlier attempt", "Faint dotted", "Used by an earlier attempt in the same source."),
    ("Edge: strategy change", "Amber", "Recorded change of the preferred route at this choice point."),
    ("Sensor badge", "Green diamond", "A defensive sensor on this node. Coral when a recorded detection happened here."),
]
theme.kv_grid([(f"{r[0]} · {r[1]}", r[2]) for r in legend_rows])
with st.expander("Node and edge states used by the map"):
    st.markdown("\n".join(f"- **{v}**" for v in NODE_STATE_LABEL.values()))
    st.markdown("\n".join(f"- **{v}**" for v in EDGE_STATE_LABEL.values()))
st.caption(
    "Click a node on the map for its role and, for guarded nodes, the configured sensor "
    "probabilities. Observed counts shown there come only from the events on the map."
)

theme.footer()
