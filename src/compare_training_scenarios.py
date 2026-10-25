"""Evaluate the scenario-aware Q-table on training scenarios over several seeds.

Writes ``results.csv`` to the output directory. Legacy run: see README.
Usage: python -m src.compare_training_scenarios [--q-table PATH] [--output-dir DIR]
"""

import argparse
import csv
from pathlib import Path

from src.baseline_policy import FixedBaselinePolicy, RandomBaselinePolicy
from src.evaluate_agent import evaluate_policy
from src.q_learning_agent import QLearningAgent


DEFAULT_Q_TABLE = "outputs/training_multiscenario/q_table.json"
DEFAULT_OUTPUT_DIR = "outputs/training_scenario_comparison"
SCENARIOS = ["a_strong_b_weak", "b_strong_a_weak"]
SEEDS = [42, 123, 2026]


def compare_training_scenarios(
    q_table_path=DEFAULT_Q_TABLE,
    output_dir=DEFAULT_OUTPUT_DIR,
    scenarios=SCENARIOS,
    seeds=SEEDS,
    episodes=100,
):
    rows = []
    for scenario in scenarios:
        for seed in seeds:
            policies = {
                "Q-learning": _fresh_agent(q_table_path, seed),
                "Random": RandomBaselinePolicy(seed=seed),
                "Fixed": FixedBaselinePolicy(),
            }
            for policy_name, policy in policies.items():
                metrics = evaluate_policy(
                    policy,
                    scenario_name=scenario,
                    episodes=episodes,
                    seed=seed,
                )
                rows.append({
                    "scenario": scenario,
                    "seed": seed,
                    "policy": policy_name,
                    **metrics,
                })

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    output_file = output_path / "results.csv"

    with output_file.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    return output_file, rows


def _fresh_agent(q_table_path, seed):
    agent = QLearningAgent(seed=seed)
    agent.load(q_table_path)
    return agent


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--q-table", default=DEFAULT_Q_TABLE)
    parser.add_argument("--output-dir", default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--episodes", type=int, default=100)
    args = parser.parse_args(argv)

    output_file, rows = compare_training_scenarios(
        q_table_path=args.q_table,
        output_dir=args.output_dir,
        episodes=args.episodes,
    )
    print(f"Results saved to {output_file}")
    print(f"Total evaluations: {len(rows)}")


if __name__ == "__main__":
    main()
