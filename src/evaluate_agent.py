
from src.baseline_policy import RandomBaselinePolicy, FixedBaselinePolicy
from src.metrics import calculate_metrics
from src.q_learning_agent import QLearningAgent
from src.simulation_environment import SimulationEnvironment
from src.defense_model import DefenseOutcome



def run_episode(environment, policy, episode_number):
    """Run one evaluation episode without training the agent."""

    state = environment.reset()
    total_reward = 0.0
    events = []

    while state.episode_status == "active":
        actions = environment.available_actions()

        if not actions:
            break

        old_state = (
            state.current_node,
            state.previous_outcome,
            state.steps,
        )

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

        if state.current_node == "database" and result.transition_allowed:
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

    metrics = calculate_metrics(episode_results, event_records)

    return metrics



import csv
from pathlib import Path


def run_full_evaluation():
    """Compare all three policies across the testing scenarios."""

    scenarios = [
        "a_very_strong",
        "b_very_strong",
        "weak_both",
        "tightening",
    ]

    output_dir = Path("outputs/evaluation")
    output_dir.mkdir(parents=True, exist_ok=True)

    rows = []

    for scenario in scenarios:
        policies = {
            "Random": RandomBaselinePolicy(seed=42),
            "Fixed": FixedBaselinePolicy(),
        }

        agent = QLearningAgent(seed=42)
        agent.load("outputs/q_table.json")
        policies["Q-learning"] = agent

        for policy_name, policy in policies.items():
            metrics = evaluate_policy(
                policy,
                scenario,
                episodes=100,
                seed=42,
            )

            rows.append({
                "scenario": scenario,
                "policy": policy_name,
                **metrics,
            })

    output_file = output_dir / "evaluation_results.csv"

    with output_file.open("w", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=rows[0].keys(),
        )
        writer.writeheader()
        writer.writerows(rows)

    print(f"Evaluation results saved to {output_file}")


if __name__ == "__main__":
    run_full_evaluation()
