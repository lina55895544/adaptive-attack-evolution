"""Real Results: every value comes from a saved experiment output file.

Nothing on this page is generated for display. When a file is missing, the
page says so and names the command that creates it.
"""

import json
import sys
from pathlib import Path

import pandas as pd
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from webui import data, theme  # noqa: E402
from webui.charts import OUTCOME_COLOURS, bar_chart, grouped_hbar, line_chart, policy_colours  # noqa: E402
from webui.tokens import CHART_COLORS  # noqa: E402
from webui.network_map import render_map  # noqa: E402

PIPELINE_COMMAND = "python -m src.run_experiments --seeds 42 123 2026"

theme.inject_theme()
theme.hero(
    "REAL RESULTS",
    "Saved experiment outputs",
    "Five views over the files written by the training, attack-evolution and evaluation "
    "scripts. Change the results folder or seed in the sidebar.",
)
theme.show_badge("HISTORICAL RESULTS")


@st.cache_data(show_spinner=False)
def cached_seed_dirs(root):
    return data.discover_seed_dirs(root)


@st.cache_data(show_spinner=False)
def cached_attack(seed_dir, scenario):
    run = data.load_attack_run(seed_dir, scenario)
    return {
        "log": run["log"],
        "summary": run["summary"],
        "evolved": run["evolved"],
    }


@st.cache_data(show_spinner=False)
def cached_training(seed_dir, variant):
    run = data.load_training_run(seed_dir, variant)
    return run


@st.cache_data(show_spinner=False)
def cached_evaluation(seed_dir, variant):
    return data.load_evaluation(seed_dir, variant)


# ───────────────────────── Sidebar ─────────────────────────

with st.sidebar:
    st.header("Results source")
    results_text = st.text_input(
        "Results folder",
        str(data.DEFAULT_RESULTS_DIR.relative_to(PROJECT_ROOT)).replace("\\", "/"),
        key="results_dir",
        help="Folder with seed_<n> subfolders written by src.run_experiments.",
    )
    results_root = Path(results_text.strip())
    if not results_root.is_absolute():
        results_root = PROJECT_ROOT / results_root

    seeds = cached_seed_dirs(str(results_root))
    if not seeds:
        st.warning("No seed folders found in this folder.")
        seed_dir = None
        seed_value = None
    else:
        seed_value = st.selectbox(
            "Seed",
            [seed for seed, _ in seeds],
            key="seed",
            help="Seed used for training, attack evolution and evaluation in that folder.",
        )
        seed_dir = dict(seeds)[seed_value]

    st.caption(
        "Legacy outputs written by earlier code versions are not shown here. "
        "See Method & Limitations."
    )

if seed_dir is None:
    theme.empty_state(
        "No experiment outputs yet",
        f"{results_root} does not contain seed_<n> folders. Nothing is shown in their place.",
        PIPELINE_COMMAND,
    )
    theme.footer()
    st.stop()

manifest = data.read_manifest(seed_dir)
if manifest.ok:
    cfg = manifest.data.get("config", {})
    st.caption(
        f"Seed {seed_value} · created {manifest.data.get('created_utc', '?')} · "
        f"training episodes {cfg.get('training_episodes', '?')} · "
        f"evaluation episodes {cfg.get('evaluation_episodes', '?')} · "
        f"attack attempts {cfg.get('attack_attempts', '?')} · max steps {cfg.get('max_steps', '?')}"
    )
else:
    st.caption(f"No manifest.json for this seed ({manifest.message}).")

scenarios = data.attack_scenarios(seed_dir)
tab_path, tab_log, tab_defense, tab_q, tab_compare = st.tabs(
    ["Path", "Event Log", "Defense Outcomes", "Q-Values", "Agent vs Baselines"]
)

# ───────────────────────── Path ─────────────────────────

with tab_path:
    st.subheader("Simulated route")
    source = st.radio(
        "Source",
        ["Attack evolution attempts", "Training episodes"],
        horizontal=True,
        key="path_source",
    )

    if source == "Attack evolution attempts":
        if not scenarios:
            theme.empty_state(
                "No attack-evolution runs for this seed",
                "The attack-evolution step did not write any scenario folder.",
                PIPELINE_COMMAND,
            )
        else:
            scenario = st.selectbox("Attack scenario", scenarios, key="path_attack_scenario")
            run = cached_attack(str(seed_dir), scenario)
            if theme.status_message(run["summary"], "Attempt summary", PIPELINE_COMMAND) and \
                    theme.status_message(run["log"], "Attempt log", PIPELINE_COMMAND):
                summary = run["summary"].data
                log = run["log"].data
                reached = int(summary["reached_database"].astype(str).str.lower().eq("true").sum())
                blocked = int((summary["terminal_reason"] == "blocked").sum())
                a, b, c = st.columns(3)
                a.metric("Attempts", len(summary))
                b.metric("Reached database", f"{reached} / {len(summary)}")
                c.metric("Blocked attempts", blocked)

                attempt = st.selectbox(
                    "Attempt", summary["attempt"].tolist(), key="path_attempt",
                )
                rows = log[log["attempt"] == attempt].to_dict("records")
                nodes, blocked_at = data.nodes_from_transitions(rows)
                final = summary.loc[summary["attempt"] == attempt].iloc[0]
                theme.show_map(render_map(scenario=scenario, route=nodes, blocked_at=blocked_at), height=520)
                st.write("**Route:** " + " → ".join(nodes))
                if blocked_at:
                    st.error(
                        f"Transition into `{blocked_at}` was BLOCKED. The attempt terminated "
                        f"at `{final['final_node']}` (reason: {final['terminal_reason']})."
                    )
                else:
                    st.success(
                        f"Attempt ended at `{final['final_node']}` "
                        f"(reason: {final['terminal_reason']}, total reward {final['total_reward']})."
                    )
                st.dataframe(
                    pd.DataFrame(rows)[[
                        "step", "from_node", "to_node", "outcome",
                        "transition_allowed", "reward", "terminal_reason",
                    ]],
                    hide_index=True,
                )
    else:
        variant = st.selectbox(
            "Training configuration",
            ["training_scenario_aware", "training_scenario_agnostic"],
            key="path_training_variant",
        )
        training = cached_training(str(seed_dir), variant)
        if theme.status_message(
            training["events"], "Training event log", PIPELINE_COMMAND
        ):
            events = pd.DataFrame(training["events"].data)
            episode = st.selectbox(
                "Training episode",
                sorted(events["episode"].unique()),
                key="path_episode",
            )
            episode_rows = events[events["episode"] == episode]
            scenario_name = episode_rows["scenario"].iloc[0]
            nodes, blocked_at = data.nodes_from_transitions(episode_rows.to_dict("records"))
            theme.show_map(render_map(scenario=scenario_name, route=nodes, blocked_at=blocked_at), height=520)
            st.write(f"**Scenario:** `{scenario_name}` · **Route:** " + " → ".join(nodes))
            st.dataframe(
                episode_rows[[
                    "step", "from_node", "to_node", "outcome", "transition_allowed",
                    "reward", "episode_status", "terminal_reason",
                ]],
                hide_index=True,
            )

# ───────────────────────── Event Log ─────────────────────────

with tab_log:
    st.subheader("Per-decision event log")
    theme.show_badge("HISTORICAL RESULTS", "Attack-evolution rows include the Q-values before and after each update.")

    if scenarios:
        scenario_log = st.selectbox("Scenario", scenarios, key="log_scenario")
        run = cached_attack(str(seed_dir), scenario_log)
        if theme.status_message(run["log"], "Attempt log", PIPELINE_COMMAND):
            log = run["log"].data.copy()
            attempts = sorted(log["attempt"].unique())
            chosen = st.multiselect(
                "Attempts", attempts, default=attempts[:3], key="log_attempts",
            )
            view = log[log["attempt"].isin(chosen)].copy()
            view["q_change"] = view["q_after"] - view["selected_q_before"]
            columns = [
                "attempt", "step", "from_node", "to_node", "state_previous_outcome",
                "state_steps", "prior_feedback", "available_actions",
                "selected_q_before", "outcome", "reward", "q_after", "q_change",
                "episode_status", "terminal_reason",
            ]
            st.dataframe(view[columns], hide_index=True)
            st.download_button(
                "Download this view (CSV)",
                view[columns].to_csv(index=False).encode("utf-8"),
                file_name=f"attempt_log_{scenario_log}_seed{seed_value}.csv",
                mime="text/csv",
            )
    else:
        st.info("No attack-evolution scenario folders for this seed.")

    st.subheader("Training transition events")
    variant_log = st.selectbox(
        "Training configuration",
        ["training_scenario_aware", "training_scenario_agnostic"],
        key="log_training_variant",
    )
    training = cached_training(str(seed_dir), variant_log)
    if theme.status_message(training["events"], "Training event log", PIPELINE_COMMAND):
        events = pd.DataFrame(training["events"].data)
        episodes = sorted(events["episode"].unique())
        lo, hi = st.select_slider(
            "Episode range", options=episodes, value=(episodes[0], episodes[min(9, len(episodes) - 1)]),
            key="log_episode_range",
        )
        view = events[(events["episode"] >= lo) & (events["episode"] <= hi)]
        st.dataframe(view, hide_index=True)
        st.caption(
            "Training rows do not store Q-values. Each row is one attempted transition; "
            "reward and terminal_reason are as computed by src/rewards.py and the environment."
        )

    with st.expander("Column definitions"):
        st.markdown(
            "- **attempt / episode**: independent simulation run (new environment, same Q-table).\n"
            "- **state_previous_outcome, state_steps**: the state key components with the scenario and node.\n"
            "- **prior_feedback**: outcome of the previous attempt's transition from this same state.\n"
            "- **selected_q_before / q_after**: Q-value of the chosen action before and after the update.\n"
            "- **reward**: −5 BLOCKED, −1 DETECTED, +1 NOT_DETECTED, +10 for an allowed move into the database.\n"
            "- **terminal_reason**: blocked, reached_database, dead_end or max_steps."
        )

# ───────────────────────── Defense Outcomes ─────────────────────────

with tab_defense:
    st.subheader("Defense outcomes")
    theme.show_badge("HISTORICAL RESULTS", "Counts are taken from the saved logs.")

    if scenarios:
        scenario_def = st.selectbox("Attack scenario", scenarios, key="def_scenario")
        run = cached_attack(str(seed_dir), scenario_def)
        if theme.status_message(run["log"], "Attempt log", PIPELINE_COMMAND):
            log = run["log"].data
            table = data.outcome_table(log["outcome"])
            a, b, c = st.columns(3)
            st.caption("Share of transitions in this run is shown under each count.")
            outcome_names = {"NOT_DETECTED": "Not detected", "DETECTED": "Detected", "BLOCKED": "Blocked"}
            for col, row in zip((a, b, c), table.itertuples()):
                col.metric(outcome_names.get(row.outcome, row.outcome), f"{row.count}",
                           f"{row.rate_percent:.1f}%", delta_color="off")
            st.altair_chart(bar_chart(
                table, "outcome", "count", OUTCOME_COLOURS,
                "Recorded transitions by defense outcome",
                "transitions", "defense outcome", value_format=".0f"), width="stretch")
            st.caption(f"Counts are the saved transitions of the attack-evolution run for {scenario_def}. They are not a rate over seeds.")
            by_edge = (
                log.assign(transition=log["from_node"] + " → " + log["to_node"])
                .groupby(["transition", "outcome"]).size().unstack(fill_value=0)
            )
            st.write("Outcomes per attempted transition (attack evolution):")
            st.dataframe(by_edge)

    st.subheader("Training transitions")
    variant_def = st.selectbox(
        "Training configuration",
        ["training_scenario_aware", "training_scenario_agnostic"],
        key="def_training_variant",
    )
    training = cached_training(str(seed_dir), variant_def)
    if theme.status_message(training["events"], "Training event log", PIPELINE_COMMAND):
        events = pd.DataFrame(training["events"].data)
        table = data.outcome_table(events["outcome"])
        st.dataframe(table, hide_index=True)
        by_sensor = (
            events.assign(sensor=events["sensor_id"].fillna("none (no sensor)"))
            .groupby(["sensor", "outcome"]).size().unstack(fill_value=0)
        )
        st.write("Outcomes by sensor:")
        st.dataframe(by_sensor)

    st.subheader("Held-out evaluation detections")
    evaluation = cached_evaluation(str(seed_dir), "evaluation_held_out")
    if theme.status_message(evaluation, "Held-out evaluation", PIPELINE_COMMAND):
        frame = evaluation.data.copy()
        frame["transitions"] = frame["episodes"] * frame["average_steps"]
        frame["detections_per_transition_%"] = (
            frame["detection_count"] / frame["transitions"] * 100
        )
        st.dataframe(
            frame[["scenario", "policy", "transitions", "detection_count",
                   "detections_per_transition_%", "blocked_termination_rate"]],
            hide_index=True,
        )
        st.caption(
            "transitions = episodes × average_steps (derived). detection_count counts DETECTED "
            "and BLOCKED transitions. The blocked-termination column is a percentage of episodes."
        )

# ───────────────────────── Q-Values ─────────────────────────

with tab_q:
    st.subheader("Learned Q-values")
    source_q = st.radio(
        "Table",
        ["Trained (training run)", "Evolved (after attack attempts)"],
        horizontal=True,
        key="q_source",
    )
    q_variant = st.selectbox(
        "Training configuration",
        ["training_scenario_aware", "training_scenario_agnostic"],
        key="q_training_variant",
        disabled=source_q.startswith("Evolved"),
    )
    if source_q.startswith("Trained"):
        training = cached_training(str(seed_dir), q_variant)
        loaded_q = training["q_table"]
    else:
        scenario_q = st.selectbox("Attack scenario", scenarios or ["-"], key="q_scenario")
        loaded_q = cached_attack(str(seed_dir), scenario_q)["evolved"] if scenarios else None

    if loaded_q is not None and theme.status_message(loaded_q, "Q-table", PIPELINE_COMMAND):
        table = loaded_q.data
        f1, f2, f3, f4 = st.columns(4)
        scenario_pick = f1.multiselect(
            "Scenario", sorted(table["scenario"].unique()),
            default=sorted(table["scenario"].unique())[:1], key="q_filter_scenario",
        )
        node_pick = f2.multiselect(
            "Node", sorted(table["node"].unique()),
            default=sorted(table["node"].unique()), key="q_filter_node",
        )
        action_pick = f3.multiselect(
            "Action", sorted(table["action"].unique()),
            default=sorted(table["action"].unique()), key="q_filter_action",
        )
        step_pick = f4.multiselect(
            "Steps", sorted(table["steps"].unique()),
            default=sorted(table["steps"].unique()), key="q_filter_steps",
        )
        view = table[
            table["scenario"].isin(scenario_pick)
            & table["node"].isin(node_pick)
            & table["action"].isin(action_pick)
            & table["steps"].isin(step_pick)
        ]
        st.caption(f"{len(view)} of {len(table)} entries shown · source: {loaded_q.path.name}")
        with st.expander("Table entries behind the chart"):
            st.dataframe(view, hide_index=True)
        if not view.empty:
            multi = view["scenario"].nunique() > 1
            chart = view.assign(
                state=(view["scenario"] + " · " if multi else "") + view["node"] + " · "
                + view["previous_outcome"].astype(str) + " · step " + view["steps"].astype(str)
            )
            st.altair_chart(grouped_hbar(
                chart, "state", "action", "q_value",
                {name: CHART_COLORS[i % len(CHART_COLORS)] for i, name in enumerate(sorted(chart["action"].unique()))},
                "Stored Q-values by state, one bar per action",
                "state", "Q-value"), width="stretch")
            st.caption("Each bar is one stored Q-value from the saved table, not a new run. Colours identify the action.")

    if scenarios and source_q.startswith("Evolved"):
        st.subheader("Route values across attempts")
        run = cached_attack(str(seed_dir), scenario_q)
        if theme.status_message(run["log"], "Attempt log", PIPELINE_COMMAND):
            log = run["log"].data
            route = log[log["from_node"] == "web_server"]
            if route.empty:
                st.info("This run recorded no route decisions.")
            else:
                history = pd.DataFrame(
                    [json.loads(text) for text in route["q_values_before"]],
                    index=route["attempt"].values,
                )
                history.index.name = "attempt"
                long_history = history.reset_index().melt(id_vars="attempt", var_name="action", value_name="q_value")
                st.altair_chart(line_chart(
                    long_history, "attempt", "q_value", "action",
                    {name: CHART_COLOURS[i % len(CHART_COLOURS)] for i, name in enumerate(history.columns)},
                    "Q-value before each route decision at web_server",
                    "attempt", "Q-value"), width="stretch")
                st.dataframe(
                    route[["attempt", "to_node", "outcome", "reward",
                           "prior_feedback", "q_values_before"]],
                    hide_index=True,
                )
                st.caption(
                    "Q-values recorded before each attempt's route decision at web_server. "
                    "A change between attempts comes from the Q-update after the previous attempt."
                )

# ───────────────────────── Agent vs Baselines ─────────────────────────

with tab_compare:
    st.subheader("Q-learning vs Random vs Fixed")
    view_mode = st.radio(
        "Scenario set",
        ["Held-out scenarios (not trained on)", "Training scenarios (in-distribution control)"],
        horizontal=True,
        key="cmp_mode",
    )
    variant_eval = (
        "evaluation_held_out" if view_mode.startswith("Held-out")
        else "evaluation_in_distribution"
    )

    single = cached_evaluation(str(seed_dir), variant_eval)
    if theme.status_message(single, "Evaluation results", PIPELINE_COMMAND):
        frame = single.data
        scenario_list = sorted(frame["scenario"].unique())
        scenario_cmp = st.selectbox("Scenario", scenario_list, key="cmp_scenario")
        metric = st.selectbox(
            "Metric", list(data.METRIC_DEFINITIONS), key="cmp_metric",
            format_func=lambda name: name.replace("_", " "),
        )
        st.caption(data.METRIC_DEFINITIONS[metric])

        picked = frame[frame["scenario"] == scenario_cmp]
        st.altair_chart(bar_chart(
            picked, "policy", metric, policy_colours(picked["policy"]),
            f"{metric.replace('_', ' ')} · {scenario_cmp}",
            metric.replace("_", " "), "policy", value_format=".2f"), width="stretch")
        st.dataframe(picked.drop(columns=["scenario"]), hide_index=True)

    st.subheader("Variation across training seeds")
    frames = {}
    for seed_value_all, path_all in cached_seed_dirs(str(results_root)):
        result = cached_evaluation(str(path_all), variant_eval)
        if result.ok:
            frames[seed_value_all] = result.data

    if not frames:
        theme.empty_state(
            "No evaluation results to combine",
            "No seed folder has a readable evaluation file for this scenario set.",
            PIPELINE_COMMAND,
        )
    else:
        summary = data.aggregate_across_seeds(frames)
        st.caption(f"Seeds included: {', '.join(str(s) for s in sorted(frames))}")
        scenario_agg = st.selectbox(
            "Scenario", sorted(summary["scenario"].unique()), key="cmp_agg_scenario",
        )
        agg_view = summary[summary["scenario"] == scenario_agg]
        st.dataframe(agg_view, hide_index=True)
        mean_col = f"{metric}_mean"
        std_col = f"{metric}_std"
        if mean_col in agg_view.columns:
            st.altair_chart(bar_chart(
                agg_view, "policy", mean_col, policy_colours(agg_view["policy"]),
                f"Mean {metric.replace('_', ' ')} over seeds · {scenario_agg}",
                f"mean {metric.replace('_', ' ')}", "policy",
                error=std_col, value_format=".2f"), width="stretch")
            st.caption(
                f"Bars show the mean of {metric} over seeds. Standard deviations are in "
                f"`{std_col}`. The Q-learning policy uses the table from each training seed; "
                "Random and Fixed do not depend on the training seed."
            )

    st.subheader("Trained entries available per scenario")
    training_aware = cached_training(str(seed_dir), "training_scenario_aware")
    if theme.status_message(training_aware["q_table"], "Scenario-aware Q-table", PIPELINE_COMMAND):
        table = training_aware["q_table"].data
        known = set(table["scenario"]) | set(data.TEST_SCENARIO_NAMES)
        counts = table.groupby("scenario").size().reindex(sorted(known), fill_value=0)
        st.dataframe(
            counts.rename("q_table_entries").rename_axis("scenario").reset_index(),
            hide_index=True,
        )
        st.caption(
            "Scenarios with 0 entries have no learned values, so the scenario-aware policy "
            "breaks ties uniformly, which is why it matches Random there."
        )

theme.footer()
