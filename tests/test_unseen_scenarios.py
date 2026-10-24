


import csv
from pathlib import Path

from src.baseline_policy import RandomBaselinePolicy, FixedBaselinePolicy
from src.evaluate_agent import evaluate_policy
from src.q_learning_agent import QLearningAgent

SCENARIOS = [
    "a_very_strong",
    "b_very_strong",
    "weak_both",
    "tightening",
]

SEEDS = [42, 123, 2026]
EPISODES = 100

agent = QLearningAgent(seed=42)
agent.load("outputs/training_multiscenario/q_table.json")

output_dir = Path("outputs/unseen_scenario_evaluation")
output_dir.mkdir(parents=True, exist_ok=True)

rows = []

for scenario in SCENARIOS:
    for seed in SEEDS:
        policies = {
            "Q-learning": agent,
            "Random": RandomBaselinePolicy(seed=seed),
            "Fixed": FixedBaselinePolicy(),
        }

        for policy_name, policy in policies.items():
            metrics = evaluate_policy(
                policy,
                scenario_name=scenario,
                episodes=EPISODES,
                seed=seed,
            )

            row = {
                "scenario": scenario,
                "seed": seed,
                "policy": policy_name,
                **metrics,
            }
            rows.append(row)

            print(
                f"{scenario} | seed={seed} | {policy_name} | "
                f"success={metrics['success_rate']}%"
            )

output_file = output_dir / "results.csv"

with output_file.open("w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

print(f"\nResults saved to {output_file}")
print(f"Total evaluations: {len(rows)}")
