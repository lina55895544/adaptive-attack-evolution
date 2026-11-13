"""Real Results: every value comes from a saved experiment output file.

Nothing on this page is generated for display. When a file is missing, the
page says so and names the command that creates it.
"""

import json
import sys
from pathlib import Path

import pandas as pd
import streamlit as st
import networkx as nx
import altair as alt


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from webui import data, theme  # noqa: E402
from webui.charts import (  # noqa: E402
    outcome_colours, bar_chart, grouped_bar, grouped_hbar, line_chart, policy_colours,
)
from webui.tokens import chart_colors  # noqa: E402
from webui.network_map import render_map  # noqa: E402
from src.network_model import TOPOLOGY_V3_FAMILY, build_network  # noqa: E402
from webui.analysis import route_diagram  # noqa: E402
from webui.analysis import q_evolution_rows, sensor_effectiveness  # noqa: E402
from webui.research_dashboard import (  # noqa: E402
    defense_shares, feedback_sequence, filter_evaluations, learning_evidence,
    policy_comparison, summarize_performance,
)
from src.timeline import events_from_attempt_log  # noqa: E402


def _readable_id(value):
    """Readable labels for display; source identifiers remain in saved data."""
    return str(value).replace("_", " ").strip().title()


def _outcome_label(value):
    return {
        "NOT_DETECTED": "Not detected",
        "DETECTED": "Detected",
        "BLOCKED": "Blocked",
    }.get(value, _readable_id(value))


def _compatibility_key(seed_dir):
    loaded = data.read_manifest(seed_dir)
    if not loaded.ok:
        return None
    config = loaded.data.get("config", {})
    return (
        config.get("topology_id", "aae_v1"),
        bool(config.get("sensor_c_enabled", False)),
        config.get("sensor_c_detect_prob"), config.get("sensor_c_block_prob"),
        config.get("evaluation_episodes"),
        config.get("max_decisions", config.get("max_steps")),
        config.get("event_schema_version", 1),
    )

PIPELINE_COMMAND = "python -m src.run_experiments --seeds 42 123 2026"

theme.inject_theme()
st.markdown("# Results")
theme.show_badge("VERSIONED EXPERIMENT RESULTS")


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
def cached_attack_events(seed_dir, scenario):
    """Use recorded phases when present; otherwise normalize the saved CSV."""
    folder = Path(seed_dir) / "attack_evolution" / scenario
    event_file = folder / "events.json"
    if event_file.is_file():
        loaded = data.load_json_list(event_file)
        return loaded.data if loaded.ok else []
    run = data.load_attack_run(seed_dir, scenario)
    if not run["log"].ok:
        return []
    summary = run["summary"].data if run["summary"].ok else None
    run_config = data.load_json_dict(folder / "run_config.json")
    config = run_config.data if run_config.ok else {}
    return events_from_attempt_log(
        run["log"].data, summary, run_id=f"results:{Path(seed_dir).name}:{scenario}",
        learning=bool(config.get("learn", True)),
        alpha=config.get("alpha"), gamma=config.get("gamma"),
    )


def _policy_label(value):
    return {
        "Q-learning": "Q-learning (scenario-aware)",
        "Q-learning (agnostic)": "Q-learning (scenario-unaware)",
        "Q-learning (feedback ablation)": "Q-learning (feedback ablated)",
    }.get(value, str(value))


def _reset_dashboard_scope():
    for key in (
        "dashboard_stage", "dashboard_seeds", "dashboard_scenario",
        "dashboard_policies", "dashboard_kpi_policy", "dashboard_evidence_seed",
    ):
        st.session_state.pop(key, None)


@st.cache_data(show_spinner=False)
def cached_training(seed_dir, variant):
    run = data.load_training_run(seed_dir, variant)
    return run


@st.cache_data(show_spinner=False)
def cached_evaluation(seed_dir, variant):
    return data.load_evaluation(seed_dir, variant)


# ───────────────────────── Sidebar ─────────────────────────

with st.expander("Results filters", expanded=True):
    st.subheader("Version, condition and seed")
    presets = {
        "Custom folder": None,
        "AAE v1 historical": "outputs/experiments",
        "AAE v2": "outputs/experiments_v2",
        "AAE v3 · Sensor C off": "outputs/experiments_v3/sensor_c_off",
        "AAE v3 · Sensor C low": "outputs/experiments_v3/sensor_c_low",
        "AAE v3 · Sensor C medium": "outputs/experiments_v3/sensor_c_medium",
        "AAE v3 · Sensor C high": "outputs/experiments_v3/sensor_c_high",
        "AAE v3 r2 · Sensor C off": "outputs/experiments_v3_r2/sensor_c_off",
        "AAE v3 r2 · Sensor C low": "outputs/experiments_v3_r2/sensor_c_low",
        "AAE v3 r2 · Sensor C medium": "outputs/experiments_v3_r2/sensor_c_medium",
        "AAE v3 r2 · Sensor C high": "outputs/experiments_v3_r2/sensor_c_high",
    }
    results_preset = st.selectbox(
        "Version / condition", list(presets),
        index=list(presets).index("AAE v3 r2 · Sensor C off"),
        key="results_preset",
    )
    results_text = st.text_input(
        "Results folder",
        "outputs/experiments_v2",
        key="results_dir",
        disabled=results_preset != "Custom folder",
        help="Folder with seed_<n> subfolders written by src.run_experiments.",
    )
    if presets[results_preset] is not None:
        results_text = presets[results_preset]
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
topology_id = "aae_v1"
cfg = {}
if manifest.ok:
    cfg = manifest.data.get("config", {})
    topology_id = cfg.get("topology_id", "aae_v1")
    st.caption(
        f"Seed {seed_value} · created {manifest.data.get('created_utc', '?')} · "
        f"training episodes {cfg.get('training_episodes', '?')} · "
        f"evaluation episodes {cfg.get('evaluation_episodes', '?')} · "
        f"attack attempts {cfg.get('attack_attempts', '?')} · max decisions "
        f"{cfg.get('max_decisions', cfg.get('max_steps', '?'))} · topology {topology_id}"
    )
    if topology_id in TOPOLOGY_V3_FAMILY:
        path_count = len(list(nx.all_simple_paths(
            build_network(topology_id), "attacker", "database"
        )))
        st.caption(
            f"Structural simple paths attacker → database: {path_count}. "
            "This is a graph property, not attack success or evidence of learning."
        )
else:
    st.caption(f"No manifest.json for this seed ({manifest.message}).")

scenarios = data.attack_scenarios(seed_dir)
training_variants = ["training_scenario_aware", "training_scenario_agnostic"]
if topology_id in TOPOLOGY_V3_FAMILY:
    training_variants.append("training_feedback_ablation")

all_seed_dirs = cached_seed_dirs(str(results_root))
compatibility = _compatibility_key(seed_dir)
if compatibility is None:
    compatible_seed_dirs = [(seed_value, seed_dir)]
else:
    compatible_seed_dirs = [
        (candidate_seed, candidate_dir)
        for candidate_seed, candidate_dir in all_seed_dirs
        if _compatibility_key(candidate_dir) == compatibility
    ]
compatible_seed_values = [seed for seed, _ in compatible_seed_dirs]

st.markdown("### Research scope")
with st.expander("Evaluation filters", expanded=True):
    st.button("Reset filters", key="dashboard_reset", on_click=_reset_dashboard_scope)
    evaluation_label = st.radio(
        "Evaluation set",
        ["Held-out scenarios", "In-distribution scenarios"],
        horizontal=True, key="dashboard_stage",
        help="Held-out and training scenarios stay separate; they are never pooled.",
    )
    dashboard_eval_variant = (
        "evaluation_held_out" if evaluation_label == "Held-out scenarios"
        else "evaluation_in_distribution"
    )
    dashboard_seed_values = st.multiselect(
        "Compatible training seeds",
        compatible_seed_values,
        default=compatible_seed_values,
        key="dashboard_seeds",
        help="Only seeds with matching topology, sensor setup, evaluation settings, and schema are eligible.",
    )
    dashboard_frames = []
    dashboard_load_notes = []
    seed_map = dict(compatible_seed_dirs)
    for dashboard_seed in dashboard_seed_values:
        loaded_eval = cached_evaluation(
            str(seed_map[dashboard_seed]), dashboard_eval_variant,
        )
        if loaded_eval.ok:
            part = loaded_eval.data.copy()
            if "seed" not in part:
                part["seed"] = dashboard_seed
            dashboard_frames.append(part)
        else:
            dashboard_load_notes.append(f"Seed {dashboard_seed}: {loaded_eval.message or loaded_eval.status}")
    dashboard_all_frame = filter_evaluations(dashboard_frames)
    dashboard_scenario_options = (
        sorted(dashboard_all_frame["scenario"].dropna().unique())
        if not dashboard_all_frame.empty and "scenario" in dashboard_all_frame else []
    )
    if dashboard_scenario_options:
        dashboard_scenario = st.selectbox(
            "Scenario", dashboard_scenario_options,
            key="dashboard_scenario", format_func=_readable_id,
        )
        dashboard_scenario_frame = dashboard_all_frame[
            dashboard_all_frame["scenario"] == dashboard_scenario
        ].copy()
        dashboard_policy_options = (
            sorted(dashboard_scenario_frame["policy"].dropna().unique())
            if "policy" in dashboard_scenario_frame else []
        )
        dashboard_policy_values = st.multiselect(
            "Policies to compare", dashboard_policy_options,
            default=dashboard_policy_options, key="dashboard_policies",
            format_func=_policy_label,
        )
        dashboard_frame = filter_evaluations(
            [dashboard_scenario_frame], policies=dashboard_policy_values,
        )
        dashboard_kpi_policy_options = dashboard_policy_values
        dashboard_kpi_policy = st.selectbox(
            "Policy for KPI cards",
            dashboard_kpi_policy_options,
            index=(dashboard_kpi_policy_options.index("Q-learning")
                   if "Q-learning" in dashboard_kpi_policy_options else 0),
            key="dashboard_kpi_policy", format_func=_policy_label,
        ) if dashboard_kpi_policy_options else None
    else:
        dashboard_scenario = None
        dashboard_scenario_frame = pd.DataFrame()
        dashboard_policy_options = []
        dashboard_policy_values = []
        dashboard_frame = pd.DataFrame()
        dashboard_kpi_policy = None
        st.info("No compatible evaluation rows match this scope.")
    st.caption(
        f"{topology_id} · {evaluation_label} · "
        f"{len(dashboard_seed_values)} of {len(compatible_seed_values)} compatible seeds"
        + (f" · Sensor C {'on' if cfg.get('sensor_c_enabled') else 'off'}"
           if topology_id in TOPOLOGY_V3_FAMILY else "")
    )
    for note in dashboard_load_notes:
        st.caption(note)

tab_performance, tab_learning_evidence, tab_defense_impact, tab_comparisons = st.tabs(
    ["Performance Overview", "Learning Evidence", "Defense Impact", "Policy Comparisons"]
)

# ───────────────────────── Path ─────────────────────────

with tab_performance:
    st.subheader("Performance overview")
    if dashboard_frame.empty or dashboard_kpi_policy is None:
        theme.empty_state("No performance rows in this scope",
                          "Choose at least one compatible seed and an available policy.")
    else:
        kpi = summarize_performance(
            dashboard_scenario_frame, dashboard_kpi_policy, dashboard_scenario,
        )
        st.caption(
            f"{_policy_label(dashboard_kpi_policy)} · {_readable_id(dashboard_scenario)} · "
            f"{evaluation_label.lower()} · {kpi.get('seeds', 0)} seed(s)"
        )
        cards = st.columns(3)
        cards[0].metric("Database reach", "—" if kpi["reach_rate"] is None
                        else f"{kpi['reach_rate']:.1f}%")
        cards[1].metric("Detection or block", "—" if kpi["detection_rate"] is None
                        else f"{kpi['detection_rate'] * 100:.1f}%")
        cards[2].metric("Block rate", "Not recorded" if kpi["block_rate"] is None
                        else f"{kpi['block_rate'] * 100:.1f}%")
        cards = st.columns(3)
        cards[0].metric("Mean decisions / attempt", "—" if kpi["mean_decisions"] is None
                        else f"{kpi['mean_decisions']:.2f}")
        cards[1].metric("Mean cumulative reward", "—" if kpi["mean_reward"] is None
                        else f"{kpi['mean_reward']:+.2f}")
        cards[2].metric("Evaluated attempts", "—" if kpi["attempts"] is None
                        else f"{kpi['attempts']:,}")
        st.caption(
            f"Denominators: {kpi['decisions'] or 0:,} attempted decisions and "
            f"{kpi['attempts'] or 0:,} evaluation episodes across the selected seeds. "
            "Detection-or-block includes blocked responses; the block rate is its subset."
        )

        reach = policy_comparison(
            dashboard_frame, dashboard_scenario, "success_rate", dashboard_policy_values,
        )
        if not reach.empty:
            reach["policy_label"] = reach["policy"].map(_policy_label)
            colors = {_policy_label(name): colour for name, colour in
                      policy_colours(reach["policy"]).items()}
            spread = "success_rate_std" if reach["n_seeds"].max() > 1 else None
            st.altair_chart(bar_chart(
                reach, "policy_label", "success_rate_mean", colors,
                f"Database reach rate by policy · {_readable_id(dashboard_scenario)}",
                "Reach rate (%)", "Policy", error=spread, value_format=".1f", height=250,
            ), width="stretch")
            if spread:
                st.caption(
                    "Bars show the mean of per-seed reach rates; whiskers show descriptive "
                    "standard deviation across seeds, not confidence intervals or a significance test."
                )
            else:
                st.caption("One seed is selected; no between-seed spread can be estimated.")
            with st.expander("Advanced Evidence · Performance rows"):
                st.dataframe(reach, hide_index=True, width="stretch")
        else:
            st.info("Database reach is unavailable in these saved evaluation rows.")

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
            scenario = st.selectbox("Attack scenario", scenarios, key="path_attack_scenario",
                                    format_func=_readable_id)
            run = cached_attack(str(seed_dir), scenario)
            if theme.status_message(run["summary"], "Attempt summary", PIPELINE_COMMAND) and \
                    theme.status_message(run["log"], "Attempt log", PIPELINE_COMMAND):
                summary = run["summary"].data
                log = run["log"].data
                reached = int(summary["reached_database"].astype(str).str.lower().eq("true").sum())
                blocked = (int(summary["blocked_transitions"].sum())
                           if "blocked_transitions" in summary
                           else int((summary["terminal_reason"] == "blocked").sum()))
                a, b, c = st.columns(3)
                a.metric("Attempts", len(summary))
                b.metric("Reached database", f"{reached} / {len(summary)}")
                c.metric("Blocked transitions", blocked)

                attempt = st.selectbox(
                    "Attempt", summary["attempt"].tolist(), key="path_attempt",
                )
                rows = log[log["attempt"] == attempt].to_dict("records")
                nodes, blocked_at = data.nodes_from_transitions(rows)
                final = summary.loc[summary["attempt"] == attempt].iloc[0]
                theme.show_map(render_map(scenario=scenario, route=nodes, blocked_at=blocked_at,
                                          topology_id=topology_id,
                                          sensor_c_enabled=cfg.get("sensor_c_enabled")), height=520)
                st.markdown("#### Recorded route")
                st.markdown(route_diagram({
                    "route": nodes,
                    "blocked": [row for row in rows if row.get("outcome") == "BLOCKED"],
                }), unsafe_allow_html=True)
                if blocked_at:
                    st.error(
                        f"A transition toward `{blocked_at}` was BLOCKED. The attacker remained "
                        f"at the source node and the attempt continued until `{final['final_node']}` "
                        f"(reason: {final['terminal_reason']})."
                    )
                else:
                    st.success(
                        f"Attempt ended at `{final['final_node']}` "
                        f"(reason: {final['terminal_reason']}, total reward {final['total_reward']})."
                    )
                with st.expander("Advanced Evidence · Transition evidence"):
                    st.dataframe(pd.DataFrame(rows)[[
                        "step", "from_node", "to_node", "outcome",
                        "transition_allowed", "reward", "terminal_reason",
                    ]], hide_index=True, width="stretch")
    else:
        variant = st.selectbox(
            "Training configuration",
            training_variants,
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
            theme.show_map(render_map(scenario=scenario_name, route=nodes,
                                      blocked_at=blocked_at, topology_id=topology_id,
                                      sensor_c_enabled=cfg.get("sensor_c_enabled")), height=520)
            st.markdown(f"#### {scenario_name} · recorded training route")
            st.markdown(route_diagram({
                "route": nodes,
                "blocked": episode_rows[episode_rows["outcome"] == "BLOCKED"].to_dict("records"),
            }), unsafe_allow_html=True)
            with st.expander("Advanced Evidence · Training transitions"):
                st.dataframe(episode_rows[[
                    "step", "from_node", "to_node", "outcome", "transition_allowed",
                    "reward", "episode_status", "terminal_reason",
                ]], hide_index=True, width="stretch")

# ───────────────────────── Event Log ─────────────────────────

with tab_learning_evidence:
    st.subheader("Learning evidence")
    if dashboard_scenario is None:
        theme.empty_state("No learning source selected",
                          "Choose an evaluation scenario and a compatible seed above.")
    else:
        evidence_seed_options = dashboard_seed_values or [seed_value]
        default_evidence_seed = (
            seed_value if seed_value in evidence_seed_options else evidence_seed_options[0]
        )
        evidence_seed = st.selectbox(
            "Recorded attack seed", evidence_seed_options,
            index=evidence_seed_options.index(default_evidence_seed),
            key="dashboard_evidence_seed",
        )
        evidence_events = cached_attack_events(
            str(seed_map[evidence_seed]), dashboard_scenario,
        )
        if not evidence_events:
            st.info("No decision event history is available for this seed and scenario.")
        else:
            evidence = learning_evidence(evidence_events)
            st.caption(
                f"Attack-evolution event log · seed {evidence_seed} · "
                f"{_readable_id(dashboard_scenario)} · "
                f"{sum(e.get('event_type') == 'attempt_start' for e in evidence_events)} attempts"
            )
            evidence_cards = st.columns(3)
            evidence_cards[0].metric("Recorded Q updates", evidence["q_updates"])
            evidence_cards[1].metric(
                "Blocked decisions with Q update",
                evidence["blocked_decisions_followed_by_q"],
            )
            evidence_cards[2].metric(
                "Verified preferred-action changes",
                evidence["verified_preferred_action_changes"],
            )
            evidence_cards = st.columns(3)
            evidence_cards[0].metric("Route changes between attempts", evidence["route_changes"])
            evidence_cards[1].metric(
                "Recorded random tie-breaks",
                "Not recorded" if evidence["random_tie_breaks"] is None
                else evidence["random_tie_breaks"],
            )
            evidence_cards[2].metric(
                "Recorded exploratory actions",
                "Not recorded" if evidence["exploratory_actions"] is None
                else evidence["exploratory_actions"],
            )
            st.caption(
                "A route difference is descriptive. A Q update alone does not prove a changed "
                "choice; verified preference changes require comparable state values and the "
                "new unique preferred action to have been selected."
            )

            q_rows = q_evolution_rows(evidence_events)
            pair_keys = {}
            for row in q_rows:
                if row.get("q_before") is None and row.get("q_after") is None:
                    continue
                state_text = json.dumps(row.get("state") or {}, sort_keys=True, default=str)
                pair_key = json.dumps([state_text, row.get("action")], ensure_ascii=False)
                node = (row.get("from_node") or "unknown").replace("_", " ").title()
                action = (row.get("action") or "unknown").replace("_", " ").title()
                pair_keys[pair_key] = f"{node} → {action}"
            if pair_keys:
                selected_pair = st.selectbox(
                    "Recorded state–action pair",
                    list(pair_keys), format_func=lambda key: pair_keys[key],
                    key="dashboard_q_pair",
                )
                state_text, action_name = json.loads(selected_pair)
                q_chart_rows = []
                for row in q_rows:
                    if json.dumps(row.get("state") or {}, sort_keys=True, default=str) != state_text:
                        continue
                    if row.get("action") != action_name:
                        continue
                    if row.get("q_before") is not None:
                        q_chart_rows.append({
                            "event_index": row["event_index"], "series": "Recorded before",
                            "q_value": row["q_before"],
                        })
                    if row.get("q_after") is not None:
                        q_chart_rows.append({
                            "event_index": row["event_index"], "series": "Recorded after update",
                            "q_value": row["q_after"],
                        })
                if q_chart_rows:
                    q_frame = pd.DataFrame(q_chart_rows)
                    st.altair_chart(line_chart(
                        q_frame, "event_index", "q_value", "series",
                        {"Recorded before": chart_colors()[0],
                         "Recorded after update": chart_colors()[1]},
                        "Q values for one logged state–action pair",
                        "Recorded event index", "Q value",
                    ), width="stretch")
                    st.caption(
                        "Only saved Q values are plotted. No history is reconstructed from the final Q-table."
                    )
            else:
                st.info("This event source has no recorded Q-value history.")

            defensive = [
                row for row in evidence["decision_rows"]
                if row.get("outcome") in ("DETECTED", "BLOCKED") or row.get("detected")
            ]
            if defensive:
                defense_options = {
                    row["decision_id"]: (
                        f"Attempt {row.get('attempt')} · decision {row.get('step', '?')} · "
                        f"{row.get('from_node', '?')} → {row.get('to_node', '?')} · "
                        f"{row.get('outcome', 'response not recorded')}"
                    )
                    for row in defensive if row.get("decision_id") is not None
                }
                if defense_options:
                    selected_defense = st.selectbox(
                        "Defensive response to inspect",
                        list(defense_options),
                        format_func=lambda key: defense_options[key],
                        key="dashboard_feedback_event",
                    )
                    sequence = feedback_sequence(evidence_events, selected_defense)
                    decision = sequence["decision"]
                    response_cols = st.columns(4)
                    response_cols[0].metric(
                        "Attempted transition",
                        f"{decision.get('from_node', '?')} → {decision.get('to_node', '?')}",
                    )
                    response_cols[1].metric("Defense", decision.get("outcome") or "Not recorded")
                    response_cols[2].metric(
                        "Attacker position",
                        decision.get("current_node_after")
                        or (decision.get("from_node") if not decision.get("transition_allowed")
                            else decision.get("to_node"))
                        or "Not recorded",
                    )
                    q_value = decision.get("q_after")
                    response_cols[3].metric(
                        "Reward / Q after",
                        f"{decision.get('reward', '—')} / "
                        f"{q_value if q_value is not None else 'not recorded'}",
                    )
                    following = sequence["next_decision"]
                    if following is None:
                        st.caption("No later decision was recorded in this source.")
                    elif sequence["next_relation"] == "same_attempt":
                        st.caption(
                            f"Same-attempt continuation: decision {following.get('step', '?')} "
                            f"attempted {following.get('from_node', '?')} → {following.get('to_node', '?')}."
                        )
                    else:
                        st.caption(
                            f"No same-attempt continuation was recorded. The next chronological "
                            f"decision is from attempt {following.get('attempt')}; this ordering "
                            "does not establish a causal effect across attempts."
                        )

            ablation_policies = [
                policy for policy in ("Q-learning", "Q-learning (feedback ablation)")
                if policy in dashboard_policy_options
            ]
            ablation = policy_comparison(
                dashboard_scenario_frame, dashboard_scenario,
                "success_rate", ablation_policies,
            )
            if len(ablation_policies) == 2 and not ablation.empty:
                ablation["policy_label"] = ablation["policy"].map(_policy_label)
                ablation_colors = {
                    _policy_label(name): colour for name, colour in
                    policy_colours(ablation["policy"]).items()
                }
                st.altair_chart(bar_chart(
                    ablation, "policy_label", "success_rate_mean", ablation_colors,
                    "Feedback enabled vs feedback ablated · database reach",
                    "Reach rate (%)", "Policy",
                    error=("success_rate_std" if ablation["n_seeds"].max() > 1 else None),
                    value_format=".1f", height=190,
                ), width="stretch")
                full = summarize_performance(
                    dashboard_scenario_frame, "Q-learning", dashboard_scenario,
                )
                ablated = summarize_performance(
                    dashboard_scenario_frame, "Q-learning (feedback ablation)",
                    dashboard_scenario,
                )
                if full.get("reach_rate") is not None and ablated.get("reach_rate") is not None:
                    difference = full["reach_rate"] - ablated["reach_rate"]
                    st.info(
                        f"Observed difference in this selected scope: {difference:+.1f} percentage "
                        "points for feedback-enabled reach rate. These descriptive saved results "
                        "do not establish a clear success advantage or statistical significance."
                    )
            with st.expander("Advanced Evidence · Learning event rows"):
                st.dataframe(pd.DataFrame(evidence["decision_rows"]), hide_index=True,
                             width="stretch")

    st.subheader("Per-decision event log")
    theme.show_badge("HISTORICAL RESULTS", "Attack-evolution rows include the Q-values before and after each update.")

    if scenarios:
        scenario_log = st.selectbox("Scenario", scenarios, key="log_scenario",
                                    format_func=_readable_id)
        run = cached_attack(str(seed_dir), scenario_log)
        if theme.status_message(run["log"], "Attempt log", PIPELINE_COMMAND):
            log = run["log"].data.copy()
            attempts = sorted(log["attempt"].unique())
            chosen = st.multiselect(
                "Attempts", attempts, default=attempts[:3], key="log_attempts",
            )
            view = log[log["attempt"].isin(chosen)].copy()
            view["q_change"] = view["q_after"] - view["selected_q_before"]
            if "state_defense_mode" in view:
                columns = [
                    "attempt", "step", "from_node", "to_node", "state_defense_mode",
                    "state_progress_steps", "prior_feedback", "available_actions",
                    "selected_q_before", "outcome", "reward", "q_after", "q_change",
                    "decision_count", "progress_steps", "terminal_reason",
                ]
            else:
                columns = [
                    "attempt", "step", "from_node", "to_node", "state_previous_outcome",
                    "state_steps", "prior_feedback", "available_actions",
                    "selected_q_before", "outcome", "reward", "q_after", "q_change",
                    "episode_status", "terminal_reason",
                ]
            with st.expander("Advanced Evidence · Per-decision events"):
                st.dataframe(view[columns], hide_index=True, width="stretch")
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
        training_variants,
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
        with st.expander("Advanced Evidence · Training transition rows"):
            st.dataframe(view, hide_index=True, width="stretch")
        st.caption(
            "Training rows do not store Q-values. Each row is one attempted transition; "
            "reward and terminal_reason are as computed by src/rewards.py and the environment."
        )

    with st.expander("Advanced Evidence · Column definitions"):
        st.markdown(
            "- **attempt / episode**: independent simulation run (new environment, same Q-table).\n"
            "- **state fields**: v1 logged previous outcome and step count; v2 logs defense mode and progress steps.\n"
            "- **prior_feedback**: outcome of the previous attempt's transition from this same state.\n"
            "- **selected_q_before / q_after**: Q-value of the chosen action before and after the update.\n"
            "- **reward**: −5 BLOCKED, −1 DETECTED, +1 NOT_DETECTED, +10 for an allowed move into the database.\n"
            "- **terminal_reason**: reached_database, dead_end or the external max_decisions safety cap. BLOCKED continues the attempt."
        )

# ───────────────────────── Learning Progression ─────────────────────────

with tab_learning_evidence:
    st.subheader("Training progression")
    variant_progress = st.selectbox(
        "Training configuration", training_variants, key="progress_training_variant",
    )
    training_progress = cached_training(str(seed_dir), variant_progress)
    if theme.status_message(training_progress["results"], "Training progression", PIPELINE_COMMAND):
        progress_frame = training_progress["results"].data.copy().sort_values("episode")
        window = min(50, max(1, len(progress_frame) // 10))
        progress_frame["reached_database"] = progress_frame["final_node"].eq("database").astype(float)
        progress_frame["rolling_reach_rate"] = (
            progress_frame["reached_database"].rolling(window, min_periods=1).mean() * 100
        )
        progress_frame["rolling_reward"] = (
            progress_frame["total_reward"].rolling(window, min_periods=1).mean()
        )
        progress_frame["rolling_decisions"] = (
            progress_frame["decision_count" if "decision_count" in progress_frame else "steps"]
            .rolling(window, min_periods=1).mean()
        )
        for metric_name, label, title in (
            ("rolling_reach_rate", "Rolling target reach rate (%)", "Target reach during training"),
            ("rolling_reward", "Rolling mean reward", "Reward during training"),
            ("rolling_decisions", "Rolling mean decisions", "Decisions per episode during training"),
            ("epsilon", "Exploration probability", "Exploration schedule"),
        ):
            chart_frame = progress_frame[["episode", metric_name]].rename(columns={metric_name: "value"})
            chart_frame["series"] = label
            st.altair_chart(line_chart(
                chart_frame, "episode", "value", "series", {label: chart_colors()[0]},
                title, "training episode", label,
            ), width="stretch")
        st.caption(
            f"Each line uses the saved per-episode training results. Reach rate, reward and "
            f"decision count use a trailing window of {window} episodes; this is descriptive, "
            "not a convergence test or held-out evaluation."
        )
        st.download_button(
            "Download training progression (CSV)",
            progress_frame.to_csv(index=False).encode("utf-8"),
            file_name=f"training_progress_{variant_progress}_seed{seed_value}.csv",
            mime="text/csv",
        )


# ───────────────────────── Defense Outcomes ─────────────────────────

with tab_defense_impact:
    st.subheader("Defense impact")
    if dashboard_frame.empty:
        st.info("No held-out or in-distribution defense metrics are available for this scope.")
    else:
        shares = defense_shares(dashboard_frame)
        if not shares.empty:
            denominators = (
                dashboard_frame.groupby("policy", as_index=False)["decision_count"].sum()
                .rename(columns={"decision_count": "denominator"})
            )
            defense_plot = shares.groupby(
                ["policy", "outcome"], as_index=False,
            )["count"].sum().merge(denominators, on="policy", how="left")
            defense_plot["share"] = defense_plot["count"] / defense_plot["denominator"]
            defense_plot["policy_label"] = defense_plot["policy"].map(_policy_label)
            colors = {
                "Not detected": outcome_colours()["NOT_DETECTED"],
                "Detected · movement allowed": outcome_colours()["DETECTED"],
                "Blocked": outcome_colours()["BLOCKED"],
                "Detected / blocked (combined)": outcome_colours()["DETECTED"],
            }
            defense_chart = alt.Chart(defense_plot).mark_bar().encode(
                y=alt.Y("policy_label:N", sort=None, title="Policy",
                        axis=alt.Axis(labelLimit=230)),
                x=alt.X("share:Q", stack="zero", title="Share of attempted decisions",
                        axis=alt.Axis(format="%")),
                color=alt.Color("outcome:N", scale=alt.Scale(
                    domain=list(colors), range=list(colors.values()),
                ), legend=alt.Legend(orient="bottom", title=None)),
                tooltip=[
                    alt.Tooltip("policy_label:N", title="Policy"),
                    alt.Tooltip("outcome:N", title="Recorded response"),
                    alt.Tooltip("count:Q", title="Decisions", format=","),
                    alt.Tooltip("denominator:Q", title="Attempted decisions", format=","),
                    alt.Tooltip("share:Q", title="Share", format=".1%"),
                ],
            ).properties(
                width="container", height=max(170, 40 * defense_plot["policy"].nunique()),
                title=f"Recorded defense responses · {_readable_id(dashboard_scenario)}",
            )
            st.altair_chart(defense_chart, width="stretch")
            st.caption(
                f"Denominator: {int(dashboard_frame['decision_count'].sum()):,} saved decisions "
                f"across {len(dashboard_seed_values)} selected seed(s). Detection includes "
                "blocked decisions; blocks are split out as a subset, so the displayed response "
                "segments are mutually exclusive."
            )
        else:
            st.info("This evaluation schema does not record enough fields to separate defense outcomes.")

        if dashboard_seed_values and dashboard_scenario:
            defense_seed = (seed_value if seed_value in dashboard_seed_values
                            else dashboard_seed_values[0])
            defense_events = cached_attack_events(
                str(seed_map[defense_seed]), dashboard_scenario,
            )
            if defense_events:
                sensor_rows = sensor_effectiveness(
                    defense_events, topology_id, cfg.get("sensor_c_enabled"),
                )
                st.markdown("#### Sensor response evidence")
                observed_sensors = [row for row in sensor_rows if row["attempts"]]
                if observed_sensors:
                    sensor_frame = pd.DataFrame([{
                        "sensor": row["sensor"],
                        "assigned decisions": row["attempts"],
                        "detected": row["detected"],
                        "blocked": row["blocked"],
                        "not detected": row["attempts"] - row["detected"],
                        "detection share": row["detection_rate"],
                        "configuration": row["status"],
                    } for row in observed_sensors])
                    with st.expander("Advanced Evidence · Sensor denominators"):
                        st.dataframe(sensor_frame, hide_index=True, width="stretch")
                    st.caption(
                        f"Sensor counts use the recorded decisions for seed {defense_seed} and "
                        f"{_readable_id(dashboard_scenario)}. Unmonitored edges are excluded; "
                        "they are not counted as sensor misses."
                    )
                else:
                    st.info("No sensor-assigned decisions were recorded in this event source.")

    st.markdown("#### Attack-evolution transition responses")
    theme.show_badge("HISTORICAL RESULTS", "Counts are taken from the saved logs.")

    if scenarios:
        scenario_def = st.selectbox("Attack scenario", scenarios, key="def_scenario",
                                    format_func=_readable_id)
        run = cached_attack(str(seed_dir), scenario_def)
        if theme.status_message(run["log"], "Attempt log", PIPELINE_COMMAND):
            log = run["log"].data
            table = data.outcome_table(log["outcome"])
            a, b, c = st.columns(3)
            outcome_names = {"NOT_DETECTED": "Not detected", "DETECTED": "Detected", "BLOCKED": "Blocked"}
            for col, row in zip((a, b, c), table.itertuples()):
                col.metric(outcome_names.get(row.outcome, _outcome_label(row.outcome)),
                           f"{row.rate_percent:.1f}%")
                col.caption(f"{row.count:,} of {int(table['count'].sum()):,} recorded transitions")
            chart_table = table.assign(outcome=table["outcome"].map(_outcome_label))
            base_colours = outcome_colours()
            chart_colours = {_outcome_label(name): colour
                             for name, colour in base_colours.items()}
            st.altair_chart(bar_chart(
                chart_table, "outcome", "count", chart_colours,
                "Recorded transition counts by defense outcome",
                "Recorded transitions", "Defense outcome", value_format=",.0f"), width="stretch")
            st.caption(f"Source: saved attack-evolution log for {_readable_id(scenario_def)}. The three categories are mutually exclusive responses to attempted transitions; percentages use all recorded transitions in this run.")
            by_edge = (
                log.assign(transition=log["from_node"] + " → " + log["to_node"])
                .groupby(["transition", "outcome"]).size().unstack(fill_value=0)
            )
            st.write("Outcomes per attempted transition (attack evolution):")
            with st.expander("Advanced Evidence · Outcome counts by attempted edge"):
                st.dataframe(by_edge, width="stretch")

    st.subheader("Training transitions")
    variant_def = st.selectbox(
        "Training configuration",
        training_variants,
        key="def_training_variant",
    )
    training = cached_training(str(seed_dir), variant_def)
    if theme.status_message(training["events"], "Training event log", PIPELINE_COMMAND):
        events = pd.DataFrame(training["events"].data)
        table = data.outcome_table(events["outcome"])
        training_chart = table.assign(outcome=table["outcome"].map(_outcome_label))
        st.altair_chart(bar_chart(
            training_chart, "outcome", "count",
            {_outcome_label(key): value for key, value in outcome_colours().items()},
            "Training transition counts by defense outcome", "Recorded transitions",
            "Defense outcome", value_format=",.0f",
        ), width="stretch")
        st.caption(f"Source: saved {variant_def} event log · denominator: {len(events):,} recorded attempted transitions. Outcome categories are mutually exclusive.")
        with st.expander("Advanced Evidence · Training outcome counts"):
            st.dataframe(table, hide_index=True, width="stretch")
        by_sensor = (
            events.assign(sensor=events["sensor_id"].fillna("none (no sensor)"))
            .groupby(["sensor", "outcome"]).size().unstack(fill_value=0)
        )
        sensor_long = by_sensor.reset_index().melt(
            id_vars="sensor", var_name="outcome", value_name="count",
        )
        sensor_long["outcome"] = sensor_long["outcome"].map(_outcome_label)
        sensor_long["sensor_total"] = sensor_long.groupby("sensor")["count"].transform("sum")
        sensor_long["share"] = sensor_long["count"] / sensor_long["sensor_total"]
        st.altair_chart(grouped_bar(
            sensor_long, "sensor", "outcome", "share",
            {_outcome_label(key): value for key, value in outcome_colours().items()},
            "Defense outcomes within each sensor's recorded responses",
            "Sensor", "Share of responses", value_format=".0%",
        ), width="stretch")
        st.caption("Source: saved training event log · each sensor denominator is the number of recorded transitions assigned to that sensor; sensors with no observations do not appear.")
        with st.expander("Advanced Evidence · Training outcomes by sensor"):
            st.dataframe(by_sensor, width="stretch")
    st.caption("Held-out response shares are shown above using the shared scenario, policy, seed, and evaluation filters.")
# ───────────────────────── Q-Values ─────────────────────────

with tab_learning_evidence:
    st.subheader("Learned Q-values")
    source_q = st.radio(
        "Table",
        ["Trained (training run)", "Evolved (after attack attempts)"],
        horizontal=True,
        key="q_source",
    )
    q_variant = st.selectbox(
        "Training configuration",
        training_variants,
        key="q_training_variant",
        disabled=source_q.startswith("Evolved"),
    )
    if source_q.startswith("Trained"):
        training = cached_training(str(seed_dir), q_variant)
        loaded_q = training["q_table"]
    else:
        scenario_q = st.selectbox("Attack scenario", scenarios or ["-"], key="q_scenario",
                                  format_func=_readable_id)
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
            "Progress steps", sorted(table["steps"].unique()),
            default=sorted(table["steps"].unique()), key="q_filter_steps",
        )
        view = table[
            table["scenario"].isin(scenario_pick)
            & table["node"].isin(node_pick)
            & table["action"].isin(action_pick)
            & table["steps"].isin(step_pick)
        ]
        st.caption(f"{len(view)} of {len(table)} entries shown · source: {loaded_q.path.name}")
        with st.expander("Advanced Evidence · Q-table entries"):
            st.dataframe(view, hide_index=True)
        if not view.empty:
            multi = view["scenario"].nunique() > 1
            if "defense_mode" in view and view["defense_mode"].notna().any():
                state_label = (view["scenario"].astype(str).map(_readable_id) + " · "
                               + view["node"].astype(str).map(_readable_id) + " · defense="
                               + view["defense_mode"].astype(str).map(_readable_id) + " · progress="
                               + view["steps"].astype(str))
            else:
                scenario_label = view["scenario"].astype(str).map(_readable_id)
                node_label = view["node"].astype(str).map(_readable_id)
                state_label = ((scenario_label + " · " if multi else "") + node_label + " · "
                               + view["previous_outcome"].astype(str) + " · step " + view["steps"].astype(str))
            chart = view.assign(
                state=state_label,
                action_label=view["action"].astype(str).map(_readable_id),
            )
            st.altair_chart(grouped_hbar(
                chart, "state", "action_label", "q_value",
                {name: chart_colors()[i % 6] for i, name in enumerate(sorted(chart["action_label"].unique()))},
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
                    {name: chart_colors()[i % 6] for i, name in enumerate(history.columns)},
                    "Q-value before each route decision at web_server",
                    "attempt", "Q-value"), width="stretch")
                with st.expander("Advanced Evidence · Route Q-value records"):
                    st.dataframe(
                        route[["attempt", "to_node", "outcome", "reward",
                               "prior_feedback", "q_values_before"]],
                        hide_index=True, width="stretch",
                    )
                st.caption(
                    "Q-values recorded before each attempt's route decision at web_server. "
                    "A change between attempts comes from the Q-update after the previous attempt."
                )

# ───────────────────────── Agent vs Baselines ─────────────────────────

with tab_comparisons:
    st.subheader("Policy comparisons")
    st.caption(
        f"{evaluation_label} · {_readable_id(dashboard_scenario) if dashboard_scenario else 'no scenario'} · "
        f"{len(dashboard_seed_values)} compatible seed(s); policies use the shared filters above."
    )
    comparison_metrics = [
        metric for metric in ("average_reward", "average_decisions", "average_steps",
                              "detection_count", "blocked_transitions")
        if metric in dashboard_frame.columns
    ]
    if dashboard_frame.empty or not comparison_metrics:
        theme.empty_state(
            "No comparable metrics in this scope",
            "The selected evaluation source has no supported policy-comparison metric.",
        )
    else:
        metric = st.selectbox(
            "Comparison metric", comparison_metrics,
            key="dashboard_comparison_metric",
            format_func=lambda name: name.replace("_", " ").title(),
        )
        comparison = policy_comparison(
            dashboard_frame, dashboard_scenario, metric, dashboard_policy_values,
        )
        if not comparison.empty:
            comparison["policy_label"] = comparison["policy"].map(_policy_label)
            colors = {_policy_label(name): colour for name, colour in
                      policy_colours(comparison["policy"]).items()}
            spread = f"{metric}_std" if comparison["n_seeds"].max() > 1 else None
            st.altair_chart(bar_chart(
                comparison, "policy_label", f"{metric}_mean", colors,
                f"{metric.replace('_', ' ').title()} by policy",
                f"Mean {metric.replace('_', ' ')}", "Policy",
                error=spread, value_format=".2f", height=250,
            ), width="stretch")
            with st.expander("Advanced Evidence · Policy comparison rows"):
                st.dataframe(comparison, hide_index=True, width="stretch")
            st.caption(
                "Each bar is the mean of per-seed values within the selected scenario. "
                "Whiskers, when present, are descriptive standard deviations across seeds, "
                "not confidence intervals."
            )
with tab_comparisons:
    st.subheader("Sensor C conditions · AAE v3")
    if topology_id not in TOPOLOGY_V3_FAMILY:
        st.info("This comparison reads only the separate AAE v3 experiment folders.")
    else:
        conditions = ("sensor_c_off", "sensor_c_low", "sensor_c_medium", "sensor_c_high")
        experiment_root = "experiments_v3_r2" if topology_id == "aae_v3_r2" else "experiments_v3"
        comparison_frames = []
        for condition in conditions:
            condition_root = data.PROJECT_ROOT / "outputs" / experiment_root / condition
            for condition_seed, condition_seed_dir in cached_seed_dirs(str(condition_root)):
                if dashboard_seed_values and condition_seed not in dashboard_seed_values:
                    continue
                result = cached_evaluation(
                    str(condition_seed_dir), dashboard_eval_variant,
                )
                if result.ok:
                    frame = result.data.copy()
                    frame["sensor_c_condition"] = condition
                    frame["seed"] = condition_seed
                    comparison_frames.append(frame)
        if not comparison_frames:
            theme.empty_state(
                "No AAE v3 condition results found",
                "Run the v3 experiment matrix to compare Sensor C disabled and enabled settings.",
                f"python -m src.run_experiments --topology {topology_id} --sensor-c-grid all --seeds 42 123 2026",
            )
        else:
            comparison = pd.concat(comparison_frames, ignore_index=True)
            scenario_condition = dashboard_scenario
            if scenario_condition not in set(comparison["scenario"]):
                st.info("The selected scenario is not available across the Sensor C conditions.")
                scenario_condition = None
            available_metrics = [name for name in data.METRIC_DEFINITIONS
                                 if name in comparison.columns and name != "success_rate"]
            sensor_metric = st.selectbox("Metric", available_metrics,
                                         key="sensor_cmp_metric",
                                         format_func=lambda name: name.replace("_", " ").title())
            rows = comparison[
                (comparison["scenario"] == scenario_condition)
                & comparison["policy"].isin(dashboard_policy_values)
            ] if scenario_condition else pd.DataFrame()
            if rows.empty:
                st.info("No policy rows match the shared filters in these Sensor C folders.")
                summary = pd.DataFrame()
            else:
                grouped = rows.groupby(["sensor_c_condition", "policy"])[sensor_metric]
                summary = grouped.agg(["mean", "std", "count"]).reset_index()
            if not summary.empty:
                chart_frame = summary.rename(columns={"mean": sensor_metric,
                                                      "sensor_c_condition": "condition"})
                chart_frame["policy_label"] = chart_frame["policy"].map(_policy_label)
                chart_frame["series"] = chart_frame["policy_label"]
                st.altair_chart(grouped_hbar(
                    chart_frame, "condition", "series", sensor_metric,
                    {_policy_label(name): colour for name, colour in
                     policy_colours(summary["policy"]).items()},
                    f"{sensor_metric.replace('_', ' ').title()} by Sensor C setting",
                    "Sensor C condition", sensor_metric.replace("_", " ").title(),
                ), width="stretch")
                with st.expander("Advanced Evidence · Sensor C condition summaries"):
                    st.dataframe(summary, hide_index=True, width="stretch")
                st.caption(
                    f"{evaluation_label} · {_readable_id(scenario_condition)}. Means and standard "
                    "deviations are over the selected training seeds; no confidence interval or "
                    "significance test is implied."
                )

with tab_comparisons:
    st.subheader("Trained entries available per scenario")
    training_aware = cached_training(str(seed_dir), "training_scenario_aware")
    if theme.status_message(training_aware["q_table"], "Scenario-aware Q-table", PIPELINE_COMMAND):
        table = training_aware["q_table"].data
        known = set(table["scenario"]) | set(data.TEST_SCENARIO_NAMES)
        counts = table.groupby("scenario").size().reindex(sorted(known), fill_value=0)
        with st.expander("Advanced Evidence · Q-table entries by scenario"):
            st.dataframe(
                counts.rename("q_table_entries").rename_axis("scenario").reset_index(),
                hide_index=True,
            )
        st.caption(
            "Scenarios with 0 entries have no learned values, so the scenario-aware policy "
            "breaks ties uniformly, which is why it matches Random there."
        )

theme.footer()
