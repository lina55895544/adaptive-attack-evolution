"""Method & Limitations: how the study works, how to reproduce it, and what it cannot show.

Also holds the educational Q-Learning Lab. The lab is a teaching tool. It is
not a recorded experiment, and it says so on the page.
"""

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.rewards import (  # noqa: E402
    BLOCKED_REWARD,
    DETECTED_REWARD,
    NOT_DETECTED_REWARD,
    TARGET_BONUS,
)
from src.q_learning_agent import QLearningAgent  # noqa: E402
from webui import data, theme  # noqa: E402
from webui.diagrams import evidence_strip, pipeline_svg  # noqa: E402
from webui.q_lab import compute_update, repeated_updates  # noqa: E402
from webui.timeline_helpers import recorded_update_panel  # noqa: E402
from webui.charts import grouped_bar, grouped_hbar, line_chart  # noqa: E402
from webui.tokens import chart_colors  # noqa: E402

theme.inject_theme()
st.markdown("# Method & Limitations")

theme.section("method", "METHOD", "Three uses of the same engine")
theme.show_badge("CONCEPTUAL", "Describes the scripts. The numbers are on Real Results.")
st.markdown(pipeline_svg("method"), unsafe_allow_html=True)
st.markdown(
    "Reward per transition: **BLOCKED −5**, **DETECTED −1**, **NOT_DETECTED +1**, "
    "plus **+10** for an allowed move into the database (`src/rewards.py`). A blocked "
    "transition never reaches the database, so it never gets the bonus."
)

theme.section("claims", "CLAIMS", "Four different questions, four different answers")
from src.scenarios import TEST_SCENARIOS, TRAIN_SCENARIOS  # noqa: E402

st.markdown(evidence_strip([
    ("Training scenarios",
     "Which scenarios did the table learn from?",
     "Only " + ", ".join(TRAIN_SCENARIOS) + ". The episodes cycle through them."),
    ("Held-out evaluation",
     "Does a frozen policy perform on scenarios it never saw?",
     "Reported per seed on Real Results. The scenario-aware table has no entries for these scenarios."),
    ("Online adaptation",
     "Does the table change during repeated attempts on one scenario?",
     "Yes, where an attack-evolution run updates values. Adapting to one scenario is not generalisation."),
    ("Unseen generalisation",
     "Does a learned policy transfer to new scenarios?",
     "Not shown by these runs. No claim of transfer is made anywhere in this platform."),
]), unsafe_allow_html=True)
st.caption("Held-out scenarios: " + ", ".join(TEST_SCENARIOS) + ".")

theme.section("scenarios", "SCENARIOS", "Configured sensors and defense rules")
theme.show_badge("CONCEPTUAL", "Values from src/scenarios.py and src/defense_model.py. Configured, not observed.")
st.latex(r"P(\text{detected}) = d_{\text{sensor}}, \qquad P(\text{blocked} \mid \text{detected}) = b_{\text{sensor}}")
st.markdown(
    "Each guarded transition uses two random draws from the scenario's seeded generator. "
    "A draw below P(detected) makes the move DETECTED; a second draw below P(blocked | detected) "
    "makes it BLOCKED; the attempted move is denied and the agent stays at its current node. The attempt may continue from that node with another legal action, unless the decision limit has been reached. Transitions into unguarded nodes are always NOT_DETECTED."
)
from src.scenarios import ALL_SCENARIOS  # noqa: E402

scenario_rows = []
for name, sc in ALL_SCENARIOS.items():
    for sensor_name in ("Sensor A", "Sensor B"):
        profile = sc.sensors[sensor_name]
        scenario_rows.extend([
            {"scenario": name.replace("_", " ").title(),
             "setting": f"{sensor_name} · detect", "value": profile.detect_prob},
            {"scenario": name.replace("_", " ").title(),
             "setting": f"{sensor_name} · block if detected", "value": profile.block_prob},
        ])
scenario_frame = pd.DataFrame(scenario_rows)
st.altair_chart(grouped_bar(
    scenario_frame, "scenario", "setting", "value",
    {name: chart_colors()[index % len(chart_colors())]
     for index, name in enumerate(scenario_frame["setting"].unique())},
    "Configured sensor probabilities by scenario", "Scenario",
    "Configured probability", value_format=".0%",
), width="stretch")
st.caption("Source: src/scenarios.py configuration · values are configured probabilities, not observed sensor rates; blocking is conditional on detection.")
with st.expander("Advanced Evidence · Original scenario identifiers and parameters"):
    st.dataframe(pd.DataFrame([
        {
            "scenario": name, "split": sc.split,
            "Sensor A detect": sc.sensors["Sensor A"].detect_prob,
            "Sensor A block|detect": sc.sensors["Sensor A"].block_prob,
            "Sensor B detect": sc.sensors["Sensor B"].detect_prob,
            "Sensor B block|detect": sc.sensors["Sensor B"].block_prob,
            "detection boost": sc.detection_boost,
        }
        for name, sc in ALL_SCENARIOS.items()
    ]), hide_index=True)
st.caption("scenarios.py describes these values as an initial proposal to be confirmed before experiments.")

theme.section("reproduce", "REPRODUCE", "Commands")
st.markdown(
    "Run from the project root. Each seed writes its own folder and a `manifest.json` "
    "with file hashes."
)
st.code(
    "python -m pytest\n"
    "python -m src.run_experiments --seeds 42 123 2026\n"
    "streamlit run app.py",
    language="bash",
)
st.markdown(
    "Single steps: `python -m src.training --help`, `python -m src.attack_evolution --help`, "
    "`python -m src.evaluate_agent --help`."
)

theme.section("legacy", "LEGACY OUTPUTS", "Files from earlier code versions")
theme.show_badge(
    "HISTORICAL RESULTS",
    "These folders are in the repository but were written by earlier code. Real Results does not read them.",
)
legacy = [
    ("outputs/q_table.json", "Q-table whose states have no scenario field. The current loader rejects it."),
    ("outputs/training_1000/", "Same legacy state format."),
    ("outputs/attack_evolution/", "Attack log using the RETRY state, which training never learned."),
    ("outputs/evaluation/", "Evaluation from an earlier reward and state version."),
    ("outputs/evaluation_multiscenario/", "Evaluation in which the scenario-aware policy equals Random on held-out scenarios."),
    ("outputs/unseen_scenario_evaluation/", "Three-seed run from an earlier version of the agent."),
]
theme.kv_grid([(path, f"{note} · {'present' if (PROJECT_ROOT / path).exists() else 'absent'}") for path, note in legacy])

theme.section("limits", "LIMITATIONS", "Read before drawing conclusions")
limits = [
    "Held-out generalisation is not shown. The scenario-aware Q-table has no entries for held-out "
    "scenarios, so that policy breaks ties uniformly and matches Random exactly there.",
    "The scenario-agnostic table is not adaptive. It learns one route preference, so its held-out "
    "result depends on which route the training seed favoured, and it varies widely across seeds.",
    "The saved adaptive comparison has a success ceiling in five of six policy arms (200/200), "
    "so reach rate alone cannot establish a policy advantage. The random arm reaches the database "
    "in 136/200 attempts. These are descriptive results from one scenario, one topology, and five seeds.",
    "Each training seed produces one table. Variation is reported across seeds; it is not a confidence interval.",
    "The original topology has six nodes; the expanded aae_v3_r2 topology has nine. Results say nothing about larger networks, other "
    "attacker types or real defenders.",
    "Sensor probabilities are configured values that scenarios.py describes as an initial proposal.",
    "The reward values were chosen by the project team. Other values could change the learned preferences.",
    "No statistical tests are run. Small differences fall within the seed-to-seed spread on Real Results.",
    "The Simulation Explorer and Q-Learning Lab run on demand and do not save experiments.",
]
for item in limits:
    st.markdown(f"- {item}")



REWARD_PRESETS = {
    f"BLOCKED ({BLOCKED_REWARD:+.0f})": BLOCKED_REWARD,
    f"DETECTED ({DETECTED_REWARD:+.0f})": DETECTED_REWARD,
    f"NOT_DETECTED ({NOT_DETECTED_REWARD:+.0f})": NOT_DETECTED_REWARD,
    f"NOT_DETECTED into database ({NOT_DETECTED_REWARD + TARGET_BONUS:+.0f})":
        NOT_DETECTED_REWARD + TARGET_BONUS,
    "Custom": None,
}

theme.section("lab", "Q-LEARNING LAB", "One update, computed by the agent code")
theme.note("Teaching tool. The calculator below is not a recorded experiment. Recorded updates are shown in the last section.", "violet")
theme.section("formula", "THE UPDATE", "The rule")
theme.show_badge("CONCEPTUAL", "The equation used by QLearningAgent.update.")
st.latex(r"Q(s,a) \leftarrow Q(s,a) + \alpha \,\big[\, r + \gamma \max_{a'} Q(s',a') - Q(s,a) \,\big]")
st.markdown(
    """
- **Q(s,a)**: the learned value of taking action *a* in state *s* (here, the route taken from a node).
- **r**: the reward for that one transition (see `src/rewards.py`).
- **α (learning rate)**: how far one update moves the value toward the new target. 0 means no learning; 1 means replace the old value.
- **γ (discount)**: how much future value counts. 0 means only the immediate reward matters.
- **max Q(s′, a′)**: the best value available from the state reached next. It is **dropped** when the environment marks the move terminal or no next actions exist. An ordinary blocked transition is nonterminal in the simulator; the attempt may continue from the unchanged node.
"""
)

theme.section("calculator", "CALCULATOR", "Compute one update")
c1, c2 = st.columns(2)
with c1:
    current_q = st.number_input("Current Q(s, a)", value=2.0, step=0.5, key="lab_q")
    preset = st.selectbox("Reward r", list(REWARD_PRESETS), index=0, key="lab_preset")
    if REWARD_PRESETS[preset] is None:
        reward = st.number_input("Custom reward r", value=-5.0, step=0.5, key="lab_custom_r")
    else:
        reward = REWARD_PRESETS[preset]
        st.caption(f"r = {reward:+.1f} (from src/rewards.py)")
with c2:
    alpha = st.slider("α  learning rate", 0.01, 1.0, 0.1, 0.01, key="lab_alpha")
    gamma = st.slider("γ  discount factor", 0.0, 1.0, 0.95, 0.01, key="lab_gamma")
    terminal = st.checkbox("Terminal move (for this teaching calculation)", value=False, key="lab_terminal",
                           help="This calculator can illustrate any terminal transition. In the simulator, a blocked transition normally stays active; a database reach or decision cap ends the attempt.")
    next_max = st.number_input(
        "max Q(s′, a′) of the next state", value=5.0, step=0.5, disabled=terminal,
        key="lab_next", help="Ignored for terminal moves.",
    )

result = compute_update(current_q, reward, alpha, gamma, next_max, terminal)
target = result["target"]
td_error = result["td_error"]
updated = result["new_q"]
future = result["future"]

st.markdown("**Step by step**")
if terminal:
    st.latex(rf"\text{{target}} = r = {reward:.2f} \quad (\text{{terminal: no future term}})")
else:
    st.latex(
        rf"\text{{target}} = r + \gamma \cdot \max Q(s',a') = {reward:.2f} + {gamma:.2f} \cdot {future:.2f} = {target:.3f}"
    )
st.latex(rf"\delta = \text{{target}} - Q = {target:.3f} - {current_q:.2f} = {td_error:.3f}")
st.latex(rf"Q_{{\text{{new}}}} = Q + \alpha\,\delta = {current_q:.2f} + {alpha:.2f} \cdot {td_error:.3f} = {updated:.3f}")

m1, m2, m3 = st.columns(3)
m1.metric("Target", f"{target:.3f}")
m2.metric("TD error δ", f"{td_error:+.3f}")
m3.metric("New Q(s, a)", f"{updated:.3f}", f"{updated - float(current_q):+.3f}")
if result["matches_agent"]:
    st.caption("The value above matches the agent's update method for these inputs.")
else:
    st.error("The agent's result differs from the hand calculation. This should not happen.")

theme.section("repeat", "REPEATED UPDATES", "Same transition, applied again and again")
theme.show_badge("CONCEPTUAL", "Repeats the same update with the agent code. Illustrates convergence only.")
steps = st.slider("Number of repetitions", 1, 60, 25, key="lab_steps")
history = repeated_updates(current_q, reward, alpha, gamma, next_max, terminal, steps)
history_frame = pd.DataFrame({"update": range(1, len(history) + 1),
                              "series": "Q(s,a)", "Q value": history})
st.altair_chart(line_chart(
    history_frame, "update", "Q value", "series",
    {"Q(s,a)": chart_colors()[0]}, "Illustrative Q update sequence",
    "Teaching update", "Q value",
), width="stretch")
st.caption(
    f"The value moves toward {target:.2f}, the target for these inputs, by a fraction α = {alpha:.2f} each time."
)

theme.section("real", "REAL TABLE", "Values the trained agent actually learned")
theme.show_badge("HISTORICAL RESULTS", "Route decisions at web_server from the saved scenario-aware training run.")
results_root = data.DEFAULT_RESULTS_DIR
seeds = data.discover_seed_dirs(results_root)
if not seeds:
    theme.empty_state(
        "No saved training run",
        "Real trained values appear here once the experiment pipeline has written a Q-table.",
        "python -m src.run_experiments --seeds 42",
    )
else:
    seed_value = st.selectbox("Seed", [s for s, _ in seeds], key="lab_seed")
    seed_dir = dict(seeds)[seed_value]
    loaded = data.load_training_run(seed_dir, "training_scenario_aware")["q_table"]
    if theme.status_message(loaded, "Scenario-aware Q-table",
                            "python -m src.run_experiments --seeds 42"):
        table = loaded.data
        route = table[(table["node"] == "web_server") & (table["steps"] == 2)]
        pivot = route.pivot_table(index="scenario", columns="action", values="q_value")
        plot_frame = pivot.reset_index().melt(
            id_vars="scenario", var_name="action", value_name="Q value",
        )
        plot_frame["scenario_label"] = plot_frame["scenario"].astype(str).str.replace("_", " ").str.title()
        plot_frame["action_label"] = plot_frame["action"].astype(str).str.replace("_", " ").str.title()
        st.altair_chart(grouped_hbar(
            plot_frame, "scenario_label", "action_label", "Q value",
            {name: chart_colors()[index % len(chart_colors())]
             for index, name in enumerate(plot_frame["action_label"].unique())},
            "Recorded Q values for the web-server state", "Scenario", "Q value",
        ), width="stretch")
        st.caption(
            "Source: saved scenario-aware training Q table · each bar is one stored action value in the recorded web-server state; original scenario/action IDs remain in Advanced Evidence."
        )
        with st.expander("Advanced Evidence · Original learned Q-table values"):
            st.dataframe(pivot.reset_index(), hide_index=True)

theme.section("loop", "TRAINING LOOP", "How training uses the update")
theme.show_badge("CONCEPTUAL", "Describes src/training.py. Settings are the code defaults.")
c1, c2 = st.columns(2)
with c1:
    theme.card("1. Pick a move", "Epsilon-greedy: with probability ε a random available edge, otherwise the edge with the highest Q.")
    theme.card("2. Run and score", "The engine executes the move; the defense returns an outcome; src/rewards.py gives r.")
with c2:
    theme.card("3. Update once", "The chosen Q-value is updated with the rule above. Terminal moves use r only.")
    theme.card("4. Decay ε", "After each episode ε is multiplied by 0.995 down to a floor of 0.05. Episodes cycle through the training scenarios.")
st.caption(
    "Training defaults: α = 0.1, γ = 0.95, ε starts at 1.0, 1000 episodes, 10 steps maximum. "
    "Attack evolution uses the same α and γ, but no exploration."
)


recorded_update_panel()

theme.footer()
