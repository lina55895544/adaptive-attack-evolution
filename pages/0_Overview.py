"""Overview: simulation status, latest run, key metrics and recent recorded activity."""

import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from webui import theme, viewer  # noqa: E402
from webui.overview import TIMELINE_CSS, recent_activity, run_metrics, timeline_html  # noqa: E402
from webui.runs import list_runs, load_run_events  # noqa: E402
from webui.sources import load_source, source_options  # noqa: E402
from webui.network_map import render_map  # noqa: E402
from src.network_model import TOPOLOGY_IDS, build_network  # noqa: E402

theme.inject_theme()
st.html(f"<style>{TIMELINE_CSS}</style>")
st.markdown("# Overview")
overview_tab, topology_tab, research_tab = st.tabs(
    ["Project Overview", "Network Topology", "Research Method"]
)

with overview_tab:

    # Latest run: the live run on the Simulation page, else the newest saved run,
    # else the first saved experiment log.
    view = viewer._view()
    status = viewer.run_status(view) if view else None
    latest = None
    if view is not None and view.get("events"):
        cfg = view["config"]
        latest = {"title": view["label"], "events": view["events"],
                  "scenario": cfg.get("scenario"), "policy": cfg.get("policy"), "kind": "Live run"}
    else:
        saved = list_runs()
        if saved:
            name, meta, folder = saved[0]
            latest = {"title": name, "events": load_run_events(folder), "scenario": meta.get("scenario"),
                      "policy": meta.get("policy"), "kind": "Saved run"}
        else:
            options = source_options()
            if options:
                loaded = load_source(options[0])
                latest = {"title": options[0]["label"], "events": loaded["events"],
                          "scenario": loaded["scenario"], "policy": loaded["config"].get("policy"),
                          "kind": "Saved experiment"}

    top_l, top_r = st.columns(2, gap="large")
    with top_l:
        st.markdown("### Simulation status")
        running = status in ("running", "paused")
        label = {"running": "Running", "paused": "Paused", "completed": "Completed",
                 "failed": "Failed", "ready": "Ready"}.get(status, "No simulation running")
        st.markdown(f'<div class="aae-status {"on" if status == "running" else ""}"><i></i>{label}</div>',
                    unsafe_allow_html=True)
        if status is None:
            st.caption("Start one on the Simulation page.")
        else:
            st.caption(f"{len(view['events'])} events computed")
    with top_r:
        st.markdown("### Latest run")
        if latest is None:
            st.caption("No run recorded yet.")
        else:
            st.markdown(f"**{latest['kind']}** · {latest['title']}")
            st.caption(f"Scenario: {latest['scenario'] or 'not recorded'} · "
                       f"Policy: {latest['policy'] or 'not recorded'}")

    if latest is None:
        theme.empty_state(
            "Nothing to show yet",
            "Run a simulation, save it, or generate the experiment outputs.",
            "python -m src.run_experiments --seeds 42",
        )
    else:
        m = run_metrics(latest["events"])
        st.markdown("### Key metrics")
        cols = st.columns(5)
        cols[0].metric("Attempts", m["attempts"])
        cols[1].metric("Reached database", m["reached_database"])
        cols[2].metric("Detected attempts", m["detected_attempts"])
        cols[3].metric("Blocked attempts", m["blocked_attempts"])
        cols[4].metric("Transitions", m["transitions"])
        st.caption("Detected attempts include blocked ones. A transition is one move; an attempt is one run from the attacker node.")

        st.markdown("### Recent activity")
        rows = recent_activity(latest["events"])
        if rows:
            st.markdown(timeline_html(rows), unsafe_allow_html=True)
        else:
            st.caption("No transitions recorded yet.")

        b1, b2, _ = st.columns([1, 1, 2])
        b1.page_link("pages/1_Simulation.py", label="Start a simulation", width="stretch")
        b2.page_link("pages/4_Real_Results.py", label="Open results", width="stretch")


with topology_tab:
    st.subheader("Versioned directed network")
    topology_id = st.selectbox("Topology", list(TOPOLOGY_IDS), index=list(TOPOLOGY_IDS).index("aae_v3_r2"), key="overview_topology")
    graph = build_network(topology_id)
    theme.show_map(render_map(topology_id=topology_id), height=540)
    st.caption(f"{graph.number_of_nodes()} nodes · {graph.number_of_edges()} directed edges · fingerprint `{graph.graph['topology_fingerprint'][:16]}…`")
    st.caption("The directed circular graph above is the visual evidence for all modeled edges, including return directions.")

with research_tab:
    st.subheader("Research method and evidence")
    st.markdown(
        "The platform records each attempted transition, defender response, and Q update as a separate event. "
        "Replay and analysis use those recorded events; they do not infer missing outcomes from a final route or Q-table."
    )
    st.markdown(
        "**Evaluation limits:** a modeled route or detection count describes the simulation configuration and saved runs. "
        "It does not establish a real-world vulnerability, exploitability, or operational defense effectiveness."
    )
    st.page_link("pages/5_Method_Limitations.py", label="Open full method and limitations", width="stretch")
