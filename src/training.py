
import argparse
import csv
import json
from pathlib import Path

from src.q_learning_agent import QLearningAgent
from src.rewards import transition_reward
from src.scenarios import TRAIN_SCENARIOS
from src.simulation_environment import SimulationEnvironment


EPISODE_FIELDS = [
    "episode",
    "steps",
    "total_reward",
    "final_node",
    "status",
    "terminal_reason",
    "epsilon",
    "scenario",
]


def train_agent(
    episodes=100,
    max_steps=10,
    seed=42,
    output_dir="outputs",
    scenario_name="all",
    scenario_aware=True,
    scenarios=None,
):
    """Train a Q-learning agent over the training scenarios.

    Episodes cycle through the selected training scenarios in order. Each
    episode gets its own environment seeded with ``seed + episode``, while
    the agent's Q-table persists across all episodes.

    With ``scenario_aware=False`` the scenario is removed from the state key,
    so all training scenarios share one set of Q-values.
    """
    if episodes < 1:
        raise ValueError("episodes must be at least 1")

    if max_steps < 1:
        raise ValueError("max_steps must be at least 1")

    if scenarios is not None:
        # Explicit list (for example, a leave-one-out fold). Only training
        # scenario names are accepted, so held-out test scenarios cannot enter.
        scenarios = list(scenarios)
        if not scenarios:
            raise ValueError("scenarios must not be empty")
        unknown = [name for name in scenarios if name not in TRAIN_SCENARIOS]
        if unknown:
            raise ValueError(
                f"Not training scenarios: {unknown}. Choose from {list(TRAIN_SCENARIOS)}"
            )

    if scenarios is None and scenario_name != "all" and scenario_name not in TRAIN_SCENARIOS:
        raise ValueError(
            f"Unknown training scenario: {scenario_name}. "
            f"Choose 'all' or one of {list(TRAIN_SCENARIOS)}"
        )

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    agent = QLearningAgent(seed=seed, scenario_aware=scenario_aware)

    if scenarios is not None:
        training_scenarios = scenarios
    elif scenario_name == "all":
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

            # Key the decision BEFORE stepping. The environment mutates its
            # state object, so the key is built from a snapshot.
            old_key = agent.state_key(state)

            action = agent.select_action(
                old_key,
                actions,
                training=True,
            )

            state, result = environment.step(action)
            event = environment.event_log[-1]

            reward = transition_reward(
                result.outcome,
                result.transition_allowed,
                event["to_node"],
            )

            new_key = agent.state_key(state)
            done = state.episode_status != "active"
            next_actions = [] if done else environment.available_actions()

            agent.update(
                old_key,
                action,
                reward,
                new_key,
                next_actions,
                done,
            )

            total_reward += reward

            event_records.append({
                "episode": episode,
                "step": state.steps,
                "from_node": event["from_node"],
                "to_node": event["to_node"],
                "outcome": result.outcome.value,
                "detected": result.detected,
                "transition_allowed": result.transition_allowed,
                "sensor_id": result.sensor_id,
                "reward": reward,
                "episode_status": state.episode_status,
                "terminal_reason": state.terminal_reason,
                "scenario": episode_scenario,
            })

        agent.decay_epsilon()

        episode_results.append({
            "episode": episode,
            "steps": state.steps,
            "total_reward": total_reward,
            "final_node": state.current_node,
            "status": state.episode_status,
            "terminal_reason": state.terminal_reason,
            "epsilon": agent.epsilon,
            "scenario": episode_scenario,
        })

    with (output_path / "training_results.csv").open(
        "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(file, fieldnames=EPISODE_FIELDS)
        writer.writeheader()
        writer.writerows(episode_results)

    with (output_path / "event_log.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(event_records, file, indent=2, ensure_ascii=False)

    agent.save(output_path / "q_table.json")

    run_config = {
        "episodes": episodes,
        "max_steps": max_steps,
        "seed": seed,
        "scenario_name": scenario_name,
        "training_scenarios": training_scenarios,
        "scenario_aware": scenario_aware,
        "alpha": agent.alpha,
        "gamma": agent.gamma,
        "q_table_entries": len(agent.q_table),
    }

    with (output_path / "run_config.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(run_config, file, indent=2)

    return agent, episode_results


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Train the Q-learning agent on the training scenarios."
    )
    parser.add_argument("--episodes", type=int, default=1000)
    parser.add_argument("--max-steps", type=int, default=10)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument(
        "--scenario",
        default="all",
        help="'all' or one training scenario name",
    )
    parser.add_argument(
        "--output-dir",
        default="outputs/training_multiscenario",
    )
    parser.add_argument(
        "--scenario-agnostic",
        action="store_true",
        help="Share Q-values across scenarios (scenario removed from state)",
    )
    args = parser.parse_args(argv)

    agent, results = train_agent(
        episodes=args.episodes,
        max_steps=args.max_steps,
        seed=args.seed,
        output_dir=args.output_dir,
        scenario_name=args.scenario,
        scenario_aware=not args.scenario_agnostic,
    )

    print("Training completed.")
    print(f"Episodes: {len(results)}")
    print(f"Final epsilon: {agent.epsilon:.4f}")
    print("Scenarios used:", sorted({r["scenario"] for r in results}))
    print(f"Results saved in {args.output_dir}")


if __name__ == "__main__":
    main()
