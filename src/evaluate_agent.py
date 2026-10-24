
import csv
from pathlib import Path

from src.baseline_policy import RandomBaselinePolicy, FixedBaselinePolicy
from src.defense_model import DefenseOutcome
from src.metrics import calculate_metrics
from src.q_learning_agent import QLearningAgent
from src.simulation_environment import SimulationEnvironment


TEST_SCENARIOS = [
    "a_very_strong",
    "b_very_strong",
    "weak_both",
    "tightening",
]


def make_state_key(state):
    """Build the scenario-aware state key used by the trained agent."""
    return (
        state.scenario_name,
        state.current_node,
        state.previous_outcome,
        state.steps,
    )


def run_episode(environment, policy, episode_number):
    """Run one evaluation episode without updating the Q-table."""
    state = environment.reset()
    total_reward = 0.0
    events = []

    while state.episode_status == "active":
        actions = environment.available_actions()
        if not actions:
            break

        old_state = make_state_key(state)

        if isinstance(policy, QLearningAgent):
            action = policy.select_action(
                old_state, actions, training=False
            )
        else:
            action = policy.select_action(old_state, actions)

        state, result = environment.step(action)

        if result.outcome == DefenseOutcome.BLOCKED:
            reward = -5.0
        elif result.outcome == DefenseOutcome.DETECTED:
            reward = -1.0
        else:
            reward = 1.0

        if (
            state.current_node == "database"
            and result.transition_allowed
        ):
            reward += 10.0

        total_reward += reward

        events.append({
            "episode": episode_number,
            "outcome": result.outcome.value,
            "detected": result.detected,
            "episode_status": state.episode_status,
        })

    episode_result = {
        "episode": episode_number,
        "steps": state.steps,
        "total_reward": total_reward,
        "final_node": state.current_node,
        "status": state.episode_status,
    }

    return episode_result, events


def evaluate_policy(policy, scenario_name, episodes=100, seed=42):
    """Evaluate one policy over multiple simulation episodes."""
    episode_results = []
    event_records = []

    for episode_number in range(1, episodes + 1):
        environment = SimulationEnvironment(
            max_steps=10,
            scenario_name=scenario_name,
            seed=seed + episode_number,
        )

        episode_result, events = run_episode(
            environment,
            policy,
            episode_number,
        )

        episode_results.append(episode_result)
        event_records.extend(events)

    return calculate_metrics(episode_results, event_records)


def run_full_evaluation(
    q_table_path="outputs/training_multiscenario/q_table.json",
    output_dir="outputs/evaluation_multiscenario",
    episodes=100,
    seed=42,
):
    """Compare Q-learning with baselines on held-out test scenarios."""
    q_table_file = Path(q_table_path)
    if not q_table_file.is_file():
        raise FileNotFoundError(
            f"Q-table not found: {q_table_file}. "
            "Train the agent first or provide q_table_path."
        )

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    agent = QLearningAgent(seed=seed)
    agent.load(q_table_file)

    rows = []

    for scenario in TEST_SCENARIOS:
        policies = {
            "Q-learning": agent,
            "Random": RandomBaselinePolicy(seed=seed),
            "Fixed": FixedBaselinePolicy(),
        }

        for policy_name, policy in policies.items():
            metrics = evaluate_policy(
                policy,
                scenario,
                episodes=episodes,
                seed=seed,
            )

            rows.append({
                "scenario": scenario,
                "policy": policy_name,
                **metrics,
            })

    output_file = output_path / "evaluation_results.csv"

    with output_file.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=rows[0].keys(),
        )
        writer.writeheader()
        writer.writerows(rows)

    print(f"Evaluation results saved to {output_file}")


if __name__ == "__main__":
    run_full_evaluation()
