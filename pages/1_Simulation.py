"""Simulation: watch the real engine play attempts, or replay a recorded run.

Pressing Start creates a live stream from ``src.session``. The engine computes one
event at a time as the viewer asks for it. Playback of a saved run reads its
recorded events and never recomputes them.
"""

import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.baseline_policy import FixedBaselinePolicy, RandomBaselinePolicy  # noqa: E402
from src.q_learning_agent import QLearningAgent  # noqa: E402
from src.provenance import validate_q_metadata  # noqa: E402
from src.network_model import TOPOLOGY_V3_FAMILY  # noqa: E402
from src.scenarios import ALL_SCENARIOS  # noqa: E402
from src.session import SessionStream  # noqa: E402
from src.training import train_agent  # noqa: E402
from src.scenarios import TRAIN_SCENARIOS  # noqa: E402
from webui import data, theme, viewer  # noqa: E402
from webui.scenario_info import describe_profile, scenario_profile  # noqa: E402
from webui.runs import list_runs, load_run_events, new_run_id, save_run  # noqa: E402

theme.inject_theme()
st.markdown("# Simulation")

ADAPTIVE_POLICY = "Adaptive Replanning (Feedback-Driven)"


def trained_tables(topology_id, sensor_c_enabled=False, sensor_c_detect_prob=0.5,
                   sensor_c_block_prob=0.2, feedback_mode="full"):
    """Compatible trained tables: label -> (path, scenario_aware)."""
    options = {}
    roots = [data.DEFAULT_RESULTS_DIR, data.PROJECT_ROOT / "outputs" / "experiments_v2"]
    if topology_id in TOPOLOGY_V3_FAMILY:
        experiment_root = data.PROJECT_ROOT / "outputs" / (
            "experiments_v3_r2" if topology_id == "aae_v3_r2" else "experiments_v3"
        )
        roots = [experiment_root / name for name in ("sensor_c_off", "sensor_c_low", "sensor_c_medium", "sensor_c_high")]
    local_root = data.PROJECT_ROOT / "outputs" / "ui_training" / topology_id
    if local_root.is_dir():
        roots.extend(run_root for condition_root in local_root.iterdir() if condition_root.is_dir()
                     for run_root in condition_root.iterdir() if run_root.is_dir())
    for root in roots:
      for seed, seed_dir in data.discover_seed_dirs(root):
        for variant, aware, label, table_feedback in (
            ("training_scenario_aware", True, "scenario-aware", "full"),
            ("training_scenario_agnostic", False, "agnostic", "full"),
            ("training_feedback_ablation", True, "feedback ablation", "feedback_ablation"),
        ):
            path = seed_dir / variant / "q_table.json"
            if path.is_file():
                config_path = path.parent / "run_config.json"
                try:
                    import json
                    config = json.loads(config_path.read_text(encoding="utf-8"))
                except (OSError, ValueError):
                    config = {"topology_id": "aae_v1"}
                if (config.get("topology_id", "aae_v1") == topology_id
                        and config.get("state_schema_version", 1) == 2
                        and table_feedback == feedback_mode
                        and bool(config.get("sensor_c_enabled", False)) == bool(sensor_c_enabled)
                        and (not sensor_c_enabled or (
                            config.get("sensor_c_detect_prob") == sensor_c_detect_prob
                            and config.get("sensor_c_block_prob") == sensor_c_block_prob
                        ))):
                    options[f"seed {seed} · {label} · {path.parent.parent.parent.name}"] = (path, aware)
    return options


sim_config_tab, sim_training_tab, sim_run_tab = st.tabs(["Configuration", "Training", "Run Simulation"])

with sim_config_tab:

    st.markdown("### Configure")

    left, right = st.columns(2)
    with left:
        topology_id = st.selectbox("Network version", ["aae_v1", "aae_v2", "aae_v3", "aae_v3_r2"], key="sim_topology",
                                   help="Each version uses a separate directed topology and experiment folder.")
        sensor_c_enabled = False
        sensor_c_detect_prob, sensor_c_block_prob = 0.5, 0.2
        if topology_id in TOPOLOGY_V3_FAMILY:
            sensor_c_enabled = st.toggle("Enable Sensor C on Database", value=False, key="sim_sensor_c")
            sensor_c_detect_prob = st.slider("Sensor C detection probability", 0.0, 1.0, 0.5, 0.05,
                                              key="sim_sensor_c_detect", disabled=not sensor_c_enabled)
            sensor_c_block_prob = st.slider("Sensor C block probability given detection", 0.0, 1.0, 0.2, 0.05,
                                             key="sim_sensor_c_block", disabled=not sensor_c_enabled)
        feedback_mode = "full"
        if topology_id in TOPOLOGY_V3_FAMILY:
            feedback_mode = st.selectbox("Learning feedback", ["full", "feedback_ablation"],
                                         format_func=lambda x: "Full defense feedback" if x == "full" else "Feedback ablation",
                                         key="sim_feedback_mode")
        tables = trained_tables(topology_id, sensor_c_enabled, sensor_c_detect_prob,
                                sensor_c_block_prob, feedback_mode)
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
            ["Trained Q-learning", ADAPTIVE_POLICY, "Random", "Fixed (documented priority)"],
            key="sim_policy",
        )
        profile = scenario_profile(scenario, topology_id)
        st.caption(f"{profile['split'].capitalize()} scenario · "
                   + ("route-sensitive" if profile["route_sensitive"] else "route-invariant"))
        st.caption(describe_profile(profile))
        if topology_id in TOPOLOGY_V3_FAMILY:
            if sensor_c_enabled:
                st.caption(f"Sensor C on Database · P(detect)={sensor_c_detect_prob:.2f}, "
                           f"P(block | detect)={sensor_c_block_prob:.2f}.")
            else:
                st.caption("Sensor C is present on Database but disabled for this run.")
        table_label = None
        learn = False
        uses_q_learning = policy_name in ("Trained Q-learning", ADAPTIVE_POLICY)
        if uses_q_learning:
            if not tables:
                if policy_name == ADAPTIVE_POLICY:
                    learn = True
                    st.info("No compatible Q-table is available. Adaptive replanning will start with an empty Q-table and learn during this run.")
                else:
                    theme.empty_state(
                        "No trained table found",
                        "Train a compatible table above, or choose Adaptive Replanning, Random, or Fixed.",
                    )
            else:
                table_label = st.selectbox("Trained table", list(tables), key="sim_table")
                if policy_name == ADAPTIVE_POLICY:
                    learn = True
                    st.caption("Adaptive Replanning learns from each recorded defense response during this run.")
                else:
                    learn = st.toggle(
                        "Update Q-values after each transition",
                        value=True,
                        key="sim_learn",
                        help="Off: the table is only read; attempts replay the trained policy.",
                    )
        if policy_name == ADAPTIVE_POLICY and feedback_mode != "full":
            st.warning("Adaptive Replanning requires Full defense feedback. Select Full defense feedback to run this policy.")
    with right:
        attempts = st.number_input("Attempts", 1, 200, 20, 1, key="sim_attempts")
        seed = st.number_input("Seed", 0, 10_000_000, 7, 1, key="sim_seed")
        max_steps = st.slider("Maximum decisions per attempt", 1, 100, 20, key="sim_max_steps")

    can_run = not (
        (policy_name == "Trained Q-learning" and table_label is None)
        or (policy_name == ADAPTIVE_POLICY and feedback_mode != "full")
    )


with sim_training_tab:
    with st.expander("Train a new Q-learning table", expanded=not bool(tables)):
        st.caption(
            "Training uses training scenarios only. The saved table is provenance-checked "
            "and stored in a new run folder; existing tables are never overwritten."
        )
        train_scenario = st.selectbox(
            "Training scenarios",
            ["all", *TRAIN_SCENARIOS],
            format_func=lambda name: "All training scenarios" if name == "all" else name,
            key="sim_train_scenario",
        )
        training_episodes = st.number_input(
            "Training episodes", min_value=1, max_value=10000, value=1000, step=100,
            key="sim_training_episodes",
        )
        training_seed = st.number_input(
            "Training seed", min_value=0, max_value=10_000_000, value=42, step=1,
            key="sim_training_seed",
        )
        training_decisions = st.number_input(
            "Maximum decisions per training episode", min_value=1, max_value=100,
            value=20, step=1, key="sim_training_decisions",
        )
        train_feedback = "full"
        if topology_id in TOPOLOGY_V3_FAMILY:
            train_feedback = st.selectbox(
                "Training feedback", ["full", "feedback_ablation"],
                format_func=lambda name: "Full feedback" if name == "full" else "Feedback ablation",
                key="sim_train_feedback",
            )
        if st.button("Train and save table", type="secondary", key="sim_train"):
            condition = (f"sensor_c_{sensor_c_detect_prob:.2f}_{sensor_c_block_prob:.2f}"
                         if sensor_c_enabled else "sensor_c_off")
            local_condition_root = (
                data.PROJECT_ROOT / "outputs" / "ui_training" / topology_id / condition
            )
            run_id = datetime.now(timezone.utc).strftime("run_%Y%m%dT%H%M%SZ_") + uuid.uuid4().hex[:8]
            seed_root = local_condition_root / run_id / f"seed_{int(training_seed)}"
            variant = ("training_feedback_ablation" if train_feedback == "feedback_ablation"
                       else "training_scenario_aware")
            output_dir = seed_root / variant
            output_dir.mkdir(parents=True, exist_ok=False)
            progress = st.progress(0, text="Starting training…")
            progress_note = st.empty()

            def report_progress(episode, total, result):
                interval = max(1, total // 100)
                if episode == total or episode % interval == 0:
                    progress.progress(episode / total,
                                      text=f"Training episode {episode:,} of {total:,}")
                    progress_note.caption(
                        f"Latest episode: {result['scenario']} · {result['terminal_reason']} · "
                        f"reward {result['total_reward']:.1f} · decisions {result['decision_count']}"
                    )

            train_agent(
                episodes=int(training_episodes),
                max_decisions=int(training_decisions),
                seed=int(training_seed),
                output_dir=str(output_dir),
                scenario_name=train_scenario,
                scenario_aware=True,
                topology_id=topology_id,
                sensor_c_enabled=sensor_c_enabled,
                sensor_c_detect_prob=sensor_c_detect_prob,
                sensor_c_block_prob=sensor_c_block_prob,
                feedback_mode=train_feedback,
                progress_callback=report_progress,
            )
            st.success(f"Training finished. Saved a new table to `{output_dir}`.")
            st.rerun()


with sim_run_tab:
    st.markdown("### Start configured simulation")
    st.caption(f"{topology_id} · {scenario} · {policy_name} · {int(attempts)} attempts · max {int(max_steps)} decisions")
    run_clicked = st.button("Start simulation", type="primary", disabled=not can_run, key="sim_run")
    if run_clicked and can_run:
        run_id = new_run_id("live")
        started_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        if policy_name in ("Trained Q-learning", ADAPTIVE_POLICY):
            adaptive_replanning = policy_name == ADAPTIVE_POLICY
            path, aware = tables[table_label] if table_label is not None else (None, True)
            policy_label = (f"adaptive replanning (feedback-driven; {table_label})"
                            if adaptive_replanning and table_label else
                            "adaptive replanning (feedback-driven; online Q)"
                            if adaptive_replanning else
                            f"trained Q-learning ({table_label})")

            def factory(run_id=run_id, path=path, aware=aware):
                agent = QLearningAgent(alpha=0.1, gamma=0.95, epsilon=0.0, epsilon_min=0.0,
                                       seed=int(seed), scenario_aware=aware,
                                       feedback_mode=feedback_mode,
                                       collapse_defense_state=(topology_id in TOPOLOGY_V3_FAMILY))
                if path is not None:
                    validate_q_metadata(
                        path, topology_id=topology_id,
                        sensor_c_enabled=sensor_c_enabled,
                        sensor_c_detect_prob=sensor_c_detect_prob,
                        sensor_c_block_prob=sensor_c_block_prob,
                        feedback_mode=feedback_mode,
                    )
                    agent.load(path)  # fresh copy each time; source table remains read-only
                return SessionStream(agent, scenario, int(attempts), int(seed),
                                     max_steps=int(max_steps), learn=learn, run_id=run_id,
                                     policy_name=policy_label, topology_id=topology_id,
                                     sensor_c_enabled=sensor_c_enabled,
                                     sensor_c_detect_prob=sensor_c_detect_prob,
                                     sensor_c_block_prob=sensor_c_block_prob,
                                     adaptive_replanning=adaptive_replanning)
            source_path = str(path) if path is not None else None
        elif policy_name == "Random":
            policy_label = "random"
            source_path = None

            def factory(run_id=run_id):
                return SessionStream(RandomBaselinePolicy(seed=int(seed)), scenario,
                                     int(attempts), int(seed), max_steps=int(max_steps),
                                     learn=False, run_id=run_id, policy_name=policy_label,
                                     topology_id=topology_id, sensor_c_enabled=sensor_c_enabled,
                                     sensor_c_detect_prob=sensor_c_detect_prob,
                                     sensor_c_block_prob=sensor_c_block_prob)
        else:
            policy_label = "fixed (documented priority)"
            source_path = None

            def factory(run_id=run_id):
                return SessionStream(FixedBaselinePolicy(), scenario, int(attempts), int(seed),
                                     max_steps=int(max_steps), learn=False, run_id=run_id,
                                     policy_name=policy_label, topology_id=topology_id,
                                     sensor_c_enabled=sensor_c_enabled,
                                     sensor_c_detect_prob=sensor_c_detect_prob,
                                     sensor_c_block_prob=sensor_c_block_prob)

        config = {
            "scenario": scenario,
            "policy": policy_label,
            "learning": bool(learn and policy_name in ("Trained Q-learning", ADAPTIVE_POLICY)),
            "seed": int(seed),
            "attempts": int(attempts),
            "max_steps": int(max_steps),
            "max_decisions": int(max_steps),
            "topology_id": topology_id,
            "sensor_c_enabled": sensor_c_enabled,
            "sensor_c_detect_prob": sensor_c_detect_prob if sensor_c_enabled else None,
            "sensor_c_block_prob": sensor_c_block_prob if sensor_c_enabled else None,
            "feedback_mode": feedback_mode,
            "event_schema_version": 2,
            "source": source_path,
            "run_id": run_id,
            "started_at": started_at,
            "adaptive_replanning": policy_name == ADAPTIVE_POLICY,
            "avoid_blocked_edges": policy_name == ADAPTIVE_POLICY,
            "model_variant": (
                "aae_v3_r2_adaptive_replanning_v1"
                if policy_name == ADAPTIVE_POLICY else "q_learning_baseline"
            ),
            "temporary_session_run": True,
        }
        viewer.start_live(
            factory, config, label=viewer.simulation_run_label(config),
            badge="CURRENT SIMULATION RUN · TEMPORARY",
        )


with sim_run_tab:
    st.markdown("### Watch")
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
        handoff = viewer.timeline_handoff(view) if view["mode"] == "live" else None
        if st.button("View This Run in Timeline & Analysis",
                     key="sim_view_timeline", disabled=handoff is None):
            st.session_state["tl_pending_navigation"] = {
                **handoff,
                "source_key": handoff["source_key"],
            }
            st.switch_page("pages/3_Timeline_Analysis.py")
        if view["mode"] == "live" and st.button("Clear run from screen", key="sim_clear"):
            viewer.clear()
            st.rerun()

    st.markdown("### Saved runs")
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
                "topology_id": meta.get("topology_id", "aae_v1"),
                "sensor_c_enabled": meta.get("sensor_c_enabled", False),
                "sensor_c_detect_prob": meta.get("config", {}).get("sensor_c_detect_prob"),
                "sensor_c_block_prob": meta.get("config", {}).get("sensor_c_block_prob"),
            }, label=f"Recorded run {chosen}")
            st.rerun()

theme.footer()
