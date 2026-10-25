"""Charts for multi-seed held-out results (results.csv with a 'seed' column).

Defaults to the legacy run in outputs/unseen_scenario_evaluation. For the
current pipeline use src.plot_evaluation on evaluation_results.csv instead.
Usage: python -m src.plot_unseen_results [results.csv] [output_dir]
"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # headless: plots are written to files

import matplotlib.pyplot as plt
import pandas as pd


DEFAULT_INPUT = "outputs/unseen_scenario_evaluation/results.csv"

CHARTS = [
    ("success_rate", "success_rate.png", "Success Rate (%)", (0, 100)),
    ("average_reward", "average_reward.png", "Average Reward", None),
    ("detection_count", "detection_count.png", "Total Detection Events", None),
    ("blocked_termination_rate", "blocked_termination.png",
     "Blocked Termination Rate (%)", None),
]


def plot_unseen_results(input_path=DEFAULT_INPUT, output_dir=None):
    input_path = Path(input_path)
    if not input_path.is_file():
        raise FileNotFoundError(f"Results file not found: {input_path}")

    output_dir = Path(output_dir) if output_dir else input_path.parent / "plots"
    output_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(input_path)
    summary = df.groupby(["scenario", "policy"], as_index=False).mean(numeric_only=True)

    saved = []
    for metric, file_name, ylabel, ylim in CHARTS:
        pivot = summary.pivot(index="scenario", columns="policy", values=metric)
        ax = pivot.plot(kind="bar", figsize=(10, 6))
        ax.set_title(f"{ylabel} by Test Scenario (mean over seeds)")
        ax.set_xlabel("Test Scenario")
        ax.set_ylabel(ylabel)
        if ylim:
            ax.set_ylim(*ylim)
        ax.legend(title="Policy")
        plt.xticks(rotation=20, ha="right")
        plt.tight_layout()
        path = output_dir / file_name
        plt.savefig(path, dpi=200)
        plt.close()
        saved.append(path)

    return saved


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    for path in plot_unseen_results(
        args[0] if args else DEFAULT_INPUT,
        args[1] if len(args) > 1 else None,
    ):
        print(f"Saved {path}")


if __name__ == "__main__":
    main()
