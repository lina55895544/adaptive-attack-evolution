
import csv
import json
from pathlib import Path

from src.defense_model import DefenseOutcome
from src.q_learning_agent import QLearningAgent
from src.simulation_environment import SimulationEnvironment


def train_agent(
    episodes=100,
    max_steps=10,
    seed=42,
    output_dir="outputs",
    scenario_name="balanced",
):
    if episodes < 1:
        raise ValueError("episodes must be at least 1")

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    agent = QLearningAgent(seed=seed)

    environment = SimulationEnvironment(
        max_steps=max_steps,
        scenario_name=scenario_name,
        seed=seed,
    )

    episode_results = []
    event_records = []

    for episode in range(1, episodes + 1):
        state = environment.reset()
        total_reward = 0.0

        while state.episode_status == "active":
            actions = environment.available_actions()

            if not actions:
                break

            old_state = (
                state.current_node,
                state.previous_outcome,
                state.steps,
            )

            action = agent.select_action(
                old_state,
                actions,
                training=True,
            )

            # The environment obtains the defense result itself.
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

            new_state = (
                state.current_node,
                state.previous_outcome,
                state.steps,
            )

            done = state.episode_status != "active"
            next_actions = environment.available_actions()

            agent.update(
                old_state,
                action,
                reward,
                new_state,
                next_actions,
                done,
            )

            total_reward += reward

            event_records.append({
                "episode": episode,
                "step": state.steps,
                "from_node": environment.event_log[-1]["from_node"],
                "to_node": environment.event_log[-1]["to_node"],
                "outcome": result.outcome.value,
                "detected": result.detected,
                "transition_allowed": result.transition_allowed,
                "sensor_id": result.sensor_id,
                "reward": reward,
                "episode_status": state.episode_status,
                "scenario": scenario_name,
            })

        agent.decay_epsilon()

        episode_results.append({
            "episode": episode,
            "steps": state.steps,
            "total_reward": total_reward,
            "final_node": state.current_node,
            "status": state.episode_status,
            "epsilon": agent.epsilon,
            "scenario": scenario_name,
        })

    # Save episode summaries.
    with (output_path / "training_results.csv").open(
        "w", newline="", encoding="utf-8"
    ) as file:
        fieldnames = [
            "episode",
            "steps",
            "total_reward",
            "final_node",
            "status",
            "epsilon",
            "scenario",
        ]
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(episode_results)

    # Save detailed simulation events.
    with (output_path / "event_log.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(event_records, file, indent=2, ensure_ascii=False)

    # Save the trained Q-table.
    agent.save(output_path / "q_table.json")

    return agent, episode_results


if __name__ == "__main__":
    agent, results = train_agent()

    print("Training completed.")
    print(f"Episodes: {len(results)}")
    print(f"Final epsilon: {agent.epsilon:.4f}")
    print("Results saved in the outputs folder.")
