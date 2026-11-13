"""Bar charts comparing policies on each scenario, read from evaluation CSV.

Usage: python -m src.plot_evaluation [evaluation_results.csv] [output_dir]
"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # headless: plots are written to files

import matplotlib.pyplot as plt
import pandas as pd


DEFAULT_INPUT = "outputs/experiments/seed_42/evaluation_held_out/evaluation_results.csv"
DEFAULT_OUTPUT = "outputs/experiments/seed_42/evaluation_held_out/plots"

POLICY_ORDER = ["Random", "Fixed", "Q-learning", "Q-learning (agnostic)"]

METRICS = {
    "success_rate": ("Success Rate by Strategy and Scenario", "Success Rate (%)"),
    "average_reward": ("Average Reward by Strategy and Scenario", "Average Reward"),
    "average_steps": ("Average Steps by Strategy and Scenario", "Average Steps"),
    "detection_count": ("Detection Events by Strategy and Scenario", "Detection Events"),
    "blocked_termination_rate": (
        "Attempts Terminated by Blocking (legacy metric)",
        "Attempts (%)",
    ),
    "blocked_transitions": ("Blocked Transitions by Strategy and Scenario", "Blocked transitions"),
    "max_decision_termination_rate": ("Safety-Cap Terminations by Strategy and Scenario", "Attempts (%)"),
}


def plot_evaluation(input_path=DEFAULT_INPUT, output_dir=DEFAULT_OUTPUT):
    input_path = Path(input_path)
    if not input_path.is_file():
        raise FileNotFoundError(
            f"Evaluation results not found: {input_path}. "
            "Run python -m src.evaluate_agent first."
        )

    results = pd.read_csv(input_path)
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    policies = [p for p in POLICY_ORDER if p in set(results["policy"])]
    saved = []

    for metric, (title, ylabel) in METRICS.items():
        if metric not in results.columns:
            continue
        data = results.pivot(
            index="scenario", columns="policy", values=metric
        )[policies]

        ax = data.plot(kind="bar", figsize=(11, 6))
        ax.set_title(title)
        ax.set_xlabel("Held-out Scenario")
        ax.set_ylabel(ylabel)
        ax.legend(title="Strategy")
        plt.xticks(rotation=15)
        plt.tight_layout()

        file_path = output_path / f"{metric}_comparison.png"
        plt.savefig(file_path, dpi=150)
        plt.close()
        saved.append(file_path)

    return saved


if __name__ == "__main__":
    args = sys.argv[1:]
    paths = plot_evaluation(
        args[0] if len(args) > 0 else DEFAULT_INPUT,
        args[1] if len(args) > 1 else DEFAULT_OUTPUT,
    )
    for path in paths:
        print(f"Saved {path}")
