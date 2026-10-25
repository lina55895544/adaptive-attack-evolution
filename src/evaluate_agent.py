
import argparse
import csv
from pathlib import Path

from src.baseline_policy import RandomBaselinePolicy, FixedBaselinePolicy
from src.metrics import calculate_metrics
from src.q_learning_agent import QLearningAgent
from src.rewards import transition_reward
from src.simulation_environment import SimulationEnvironment


TEST_SCENARIOS = [
    "a_very_strong",
    "b_very_strong",
    "weak_both",
    "tightening",
]

DEFAULT_Q_TABLE = "outputs/training_multiscenario/q_table.json"
DEFAULT_OUTPUT_DIR = "outputs/evaluation_held_out"


def run_episode(environment, policy, episode_number):
    """Run one evaluation episode.

    The policy is only queried for actions. The Q-learning agent is called
    with ``training=False`` and never updated, so evaluation leaves the
    Q-table untouched.
    """
    state = environment.reset()
    total_reward = 0.0
    events = []

    while state.episode_status == "active":
        actions = environment.available_actions()
        if not actions:
            break

        if isinstance(policy, QLearningAgent):
            action = policy.select_action(state, actions, training=False)
        else:
            action = policy.select_action(state, actions)

        state, result = environment.step(action)

        event = environment.event_log[-1]
        reward = transition_reward(
            result.outcome,
            result.transition_allowed,
            event["to_node"],
        )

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


def evaluate_policy(
    policy,
    scenario_name,
    episodes=100,
    seed=42,
    max_steps=10,
):
    """Evaluate one policy over ``episodes`` simulation episodes.

    Episode ``i`` uses environment seed ``seed + i`` for every policy, so
    different policies face the same sequence of defense outcomes as long
    as they take the same actions.
    """
    if episodes < 1:
        raise ValueError("episodes must be at least 1")

    episode_results = []
    event_records = []

    for episode_number in range(1, episodes + 1):
        environment = SimulationEnvironment(
            max_steps=max_steps,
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


def _make_policies(q_table_path, agnostic_q_table_path, seed):
    """Build fresh policy objects so no policy state leaks between runs."""
    policies = {}

    scenario_aware_agent = QLearningAgent(seed=seed, scenario_aware=True)
    scenario_aware_agent.load(q_table_path)
    policies["Q-learning"] = scenario_aware_agent

    if agnostic_q_table_path is not None:
        agnostic_agent = QLearningAgent(seed=seed, scenario_aware=False)
        agnostic_agent.load(agnostic_q_table_path)
        policies["Q-learning (agnostic)"] = agnostic_agent

    return policies


def run_full_evaluation(
    q_table_path=DEFAULT_Q_TABLE,
    output_dir=DEFAULT_OUTPUT_DIR,
    episodes=100,
    seed=42,
    agnostic_q_table_path=None,
    max_steps=10,
    scenarios=None,
):
    """Compare Q-learning with the baselines on the held-out test scenarios.

    ``q_table_path`` is the scenario-aware table. ``agnostic_q_table_path``
    is an optional table trained with ``scenario_aware=False``. ``scenarios``
    defaults to ``TEST_SCENARIOS``; pass training scenario names to run an
    in-distribution control.
    """
    q_table_file = Path(q_table_path)
    if not q_table_file.is_file():
        raise FileNotFoundError(
            f"Q-table not found: {q_table_file}. "
            "Train the agent first or provide q_table_path."
        )

    if agnostic_q_table_path is not None:
        agnostic_file = Path(agnostic_q_table_path)
        if not agnostic_file.is_file():
            raise FileNotFoundError(
                f"Q-table not found: {agnostic_file}. "
                "Train with --scenario-agnostic first."
            )

    if episodes < 1:
        raise ValueError("episodes must be at least 1")

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    rows = []
    scenario_list = list(scenarios) if scenarios is not None else TEST_SCENARIOS

    for scenario in scenario_list:
        # Build fresh policies for every scenario so each one starts from the
        # same RNG state and the results do not depend on scenario order.
        policies = _make_policies(q_table_file, agnostic_q_table_path, seed)
        policies["Random"] = RandomBaselinePolicy(seed=seed)
        policies["Fixed"] = FixedBaselinePolicy()

        for policy_name, policy in policies.items():
            metrics = evaluate_policy(
                policy,
                scenario,
                episodes=episodes,
                seed=seed,
                max_steps=max_steps,
            )

            rows.append({
                "scenario": scenario,
                "policy": policy_name,
                "episodes": episodes,
                "seed": seed,
                **metrics,
            })

    output_file = output_path / "evaluation_results.csv"

    with output_file.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(f"Evaluation results saved to {output_file}")
    return rows


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Evaluate Q-learning, Random and Fixed on held-out scenarios."
    )
    parser.add_argument("--q-table", default=DEFAULT_Q_TABLE)
    parser.add_argument(
        "--agnostic-q-table",
        default=None,
        help="Optional scenario-agnostic Q-table to include as a policy",
    )
    parser.add_argument("--output-dir", default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--episodes", type=int, default=100)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--max-steps", type=int, default=10)
    args = parser.parse_args(argv)

    run_full_evaluation(
        q_table_path=args.q_table,
        output_dir=args.output_dir,
        episodes=args.episodes,
        seed=args.seed,
        agnostic_q_table_path=args.agnostic_q_table,
        max_steps=args.max_steps,
    )


if __name__ == "__main__":
    main()
