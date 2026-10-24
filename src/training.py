

import csv
import json
from pathlib import Path

from src.defense_model import DefenseOutcome
from src.q_learning_agent import QLearningAgent
from src.scenarios import TRAIN_SCENARIOS
from src.simulation_environment import SimulationEnvironment


def train_agent(
    episodes=100,
    max_steps=10,
    seed=42,
    output_dir="outputs",
    scenario_name="all",
):
    if episodes < 1:
        raise ValueError("episodes must be at least 1")

    if max_steps < 1:
        raise ValueError("max_steps must be at least 1")

    if scenario_name != "all" and scenario_name not in TRAIN_SCENARIOS:
        raise ValueError(
            f"Unknown training scenario: {scenario_name}. "
            f"Choose 'all' or one of {list(TRAIN_SCENARIOS)}"
        )

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    agent = QLearningAgent(seed=seed)

    if scenario_name == "all":
        training_scenarios = list(TRAIN_SCENARIOS.keys())
    else:
        training_scenarios = [scenario_name]

    episode_results = []
    event_records = []

    for episode in range(1, episodes + 1):
        episode_scenario = training_scenarios[
            (episode - 1) % len(training_scenarios)
        ]

        environment = SimulationEnvironment(
            max_steps=max_steps,
            scenario_name=episode_scenario,
            seed=seed + episode,
        )

        state = environment.reset()
        total_reward = 0.0

        while state.episode_status == "active":
            actions = environment.available_actions()

            if not actions:
                break

            # Snapshot the state BEFORE stepping. The environment mutates
            # its state object, so retaining the object itself is unsafe.
            old_state = (
                state.scenario_name,
                state.current_node,
                state.previous_outcome,
                state.steps,
            )

            action = agent.select_action(
                old_state,
                actions,
                training=True,
            )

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
                state.scenario_name,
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
                "scenario": episode_scenario,
            })

        agent.decay_epsilon()

        episode_results.append({
            "episode": episode,
            "steps": state.steps,
            "total_reward": total_reward,
            "final_node": state.current_node,
            "status": state.episode_status,
            "epsilon": agent.epsilon,
            "scenario": episode_scenario,
        })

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

    with (output_path / "event_log.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(event_records, file, indent=2, ensure_ascii=False)

    agent.save(output_path / "q_table.json")

    return agent, episode_results


if __name__ == "__main__":
    agent, results = train_agent(
        episodes=1000,
        max_steps=10,
        seed=42,
        output_dir="outputs/training_multiscenario",
        scenario_name="all",
    )

    print("Training completed.")
    print(f"Episodes: {len(results)}")
    print(f"Final epsilon: {agent.epsilon:.4f}")
    print("Scenarios used:", sorted({r["scenario"] for r in results}))
    print("Results saved in outputs/training_multiscenario")
