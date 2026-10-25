"""Simulation: watch the real engine play attempts, or replay a recorded run.

Pressing Start creates a live stream from ``src.session``. The engine computes one
event at a time as the viewer asks for it. Playback of a saved run reads its
recorded events and never recomputes them.
"""

import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.baseline_policy import FixedBaselinePolicy, RandomBaselinePolicy  # noqa: E402
from src.q_learning_agent import QLearningAgent  # noqa: E402
from src.scenarios import ALL_SCENARIOS  # noqa: E402
from src.session import SessionStream  # noqa: E402
from webui import data, theme, viewer  # noqa: E402
from webui.scenario_info import describe_profile, scenario_profile  # noqa: E402
from webui.runs import list_runs, load_run_events, new_run_id, save_run  # noqa: E402

theme.inject_theme()
theme.hero(
    "SIMULATION",
    "Watch the engine play, one event at a time",
    "Choose a scenario and a policy, then press Start. Attempts appear on the map and the "
    "timeline as the engine produces them. Saved runs replay the same recorded events.",
)
theme.toc([("configure", "Configure"), ("watch", "Watch"), ("saved", "Saved runs")])


def trained_tables():
    """Trained tables in the experiments folder: label -> (path, scenario_aware)."""
    options = {}
    for seed, seed_dir in data.discover_seed_dirs(data.DEFAULT_RESULTS_DIR):
        for variant, aware, label in (
            ("training_scenario_aware", True, "scenario-aware"),
            ("training_scenario_agnostic", False, "agnostic"),
        ):
            path = seed_dir / variant / "q_table.json"
            if path.is_file():
                options[f"seed {seed} · {label}"] = (path, aware)
    return options


# ───────────────────────── configure ─────────────────────────

theme.section("configure", "CONFIGURE", "Scenario, policy and run size")
theme.show_badge("LIVE ENGINE", "Pressing Start starts the engine. Nothing runs when the page opens.")
theme.note(
    "Goal: every attempt tries to reach the database (fixed by the environment). An attempt "
    "ends when it is blocked, reaches the database, reaches a dead end, or hits the step limit.",
    "cyan",
)

tables = trained_tables()
st.markdown(
    "<div class='aae-note cyan'>ISOLATED SIMULATION ENVIRONMENT. The agent acts only inside "
    "the simulated network. Nodes, sensors, probabilities and rewards come from the code.</div>",
    unsafe_allow_html=True,
)
left, right = st.columns(2)
with left:
    scenario = st.selectbox(
        "Scenario",
        list(ALL_SCENARIOS),
        index=list(ALL_SCENARIOS).index("a_strong_b_weak"),
        key="sim_scenario",
        format_func=lambda n: f"{n} ({ALL_SCENARIOS[n].split})",
        help="train = used to learn the table; test = held out from training.",
    )
    policy_name = st.radio(
        "Policy",
        ["Trained Q-learning", "Random", "Fixed (first listed route)"],
        key="sim_policy",
    )
    profile = scenario_profile(scenario)
    st.caption(f"{profile['split'].capitalize()} scenario · "
               + ("route-sensitive" if profile["route_sensitive"] else "route-invariant"))
    st.caption(describe_profile(profile))
    table_label = None
    learn = False
    if policy_name == "Trained Q-learning":
        if not tables:
            theme.empty_state(
                "No trained table found",
                "Trained Q-learning needs a saved Q-table. Random and Fixed still work.",
                "python -m src.run_experiments --seeds 42",
            )
        else:
            table_label = st.selectbox("Trained table", list(tables), key="sim_table")
            learn = st.toggle(
                "Update Q-values after each transition",
                value=True,
                key="sim_learn",
                help="Off: the table is only read; attempts replay the trained policy.",
            )
with right:
    attempts = st.number_input("Attempts", 1, 200, 20, 1, key="sim_attempts")
    seed = st.number_input("Seed", 0, 10_000_000, 7, 1, key="sim_seed")
    max_steps = st.slider("Maximum steps per attempt", 1, 10, 10, key="sim_max_steps")

can_run = not (policy_name == "Trained Q-learning" and table_label is None)
run_clicked = st.button("Start simulation", type="primary", disabled=not can_run, key="sim_run")

if run_clicked and can_run:
    run_id = new_run_id("live")
    if policy_name == "Trained Q-learning":
        path, aware = tables[table_label]
        policy_label = f"trained Q-learning ({table_label})"

        def factory(path=path, aware=aware):
            agent = QLearningAgent(alpha=0.1, gamma=0.95, epsilon=0.0, epsilon_min=0.0,
                                   seed=int(seed), scenario_aware=aware)
            agent.load(path)  # fresh copy each time, so the cached file is never changed
            return SessionStream(agent, scenario, int(attempts), int(seed),
                                 max_steps=int(max_steps), learn=learn, run_id=run_id,
                                 policy_name=policy_label)
        source_path = str(path)
    elif policy_name == "Random":
        policy_label = "random"
        source_path = None

        def factory():
            return SessionStream(RandomBaselinePolicy(seed=int(seed)), scenario,
                                 int(attempts), int(seed), max_steps=int(max_steps),
                                 learn=False, run_id=run_id, policy_name=policy_label)
    else:
        policy_label = "fixed (first listed route)"
        source_path = None

        def factory():
            return SessionStream(FixedBaselinePolicy(), scenario, int(attempts), int(seed),
                                 max_steps=int(max_steps), learn=False, run_id=run_id,
                                 policy_name=policy_label)

    config = {
        "scenario": scenario,
        "policy": policy_label,
        "learning": bool(learn and policy_name == "Trained Q-learning"),
        "seed": int(seed),
        "attempts": int(attempts),
        "max_steps": int(max_steps),
        "source": source_path,
        "run_id": run_id,
    }
    viewer.start_live(factory, config, label=f"Live run {run_id}")

# ───────────────────────── watch ─────────────────────────

theme.section("watch", "WATCH", "Live run or recorded playback")
view = viewer._view()
if view is None:
    theme.empty_state(
        "No run on screen",
        "Press Start simulation to start the engine, or open a saved run below.",
    )
else:
    if view["mode"] == "live" and view["done"]:
        cols = st.columns([1, 3])
        if cols[0].button("Save this run", key="sim_save", help="Finishes the run in the engine if needed, then saves it."):
            while not view["done"]:
                viewer._pull(view, 500)
            try:
                folder = save_run(view["stream"].result, view["config"],
                                  source_table=view["config"].get("source"))
                cols[1].success(f"Saved to {folder.relative_to(PROJECT_ROOT)}")
            except FileExistsError:
                cols[1].error("This run is already saved.")
    if view["mode"] == "live" and not view["done"]:
        st.caption("Press Play to watch the run, or Step to reveal one event at a time. "
                   "Saving completes the run first.")
    viewer.render()
    if view["mode"] == "live" and st.button("Clear run from screen", key="sim_clear"):
        viewer.clear()
        st.rerun()

# ───────────────────────── saved runs ─────────────────────────

theme.section("saved", "SAVED RUNS", "Replay a recorded run")
theme.show_badge("RECORDED RUN", "Replays the saved events file. Nothing is recomputed.")
saved = list_runs()
if not saved:
    theme.empty_state(
        "No saved runs yet",
        "Run a simulation and press Save this run. Saved runs are kept in outputs/runs.",
    )
else:
    lookup = {name: (meta, folder) for name, meta, folder in saved}
    chosen = st.selectbox(
        "Run",
        list(lookup),
        format_func=lambda n: f"{n} · {lookup[n][0]['policy']} · {lookup[n][0]['scenario']}",
        key="saved_pick",
    )
    meta, folder = lookup[chosen]
    if st.button("Open recorded run", key="saved_open"):
        events = load_run_events(folder)
        viewer.load_playback(events, {
            "scenario": meta["scenario"],
            "policy": meta["policy"],
            "learning": meta["learning"],
            "seed": meta["seed"],
        }, label=f"Recorded run {chosen}")
        st.rerun()

theme.footer()
