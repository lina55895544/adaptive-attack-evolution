"""Charts for one attack-evolution run, read from attempt_log.csv.

Usage: python -m src.plot_attack_evolution [attempt_log.csv] [output_dir]
"""

import csv
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # headless: plots are written to files

import matplotlib.pyplot as plt


DEFAULT_INPUT = "outputs/experiments/seed_42/attack_evolution/a_strong_b_weak/attempt_log.csv"

OUTCOME_CODES = {"BLOCKED": 0, "DETECTED": 1, "NOT_DETECTED": 2}


def plot_attack_evolution(input_path=DEFAULT_INPUT, output_dir=None):
    input_path = Path(input_path)
    if not input_path.is_file():
        raise FileNotFoundError(
            f"Attempt log not found: {input_path}. "
            "Run python -m src.attack_evolution first."
        )

    output_dir = Path(output_dir) if output_dir else input_path.parent
    output_dir.mkdir(parents=True, exist_ok=True)

    with input_path.open("r", newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    route_rows = [row for row in rows if row.get("available_actions", "").count("|") >= 1]
    if not route_rows:
        raise ValueError("No route-choice records found in the attempt log.")

    decisions = list(range(1, len(route_rows) + 1))
    routes = [row["to_node"] for row in route_rows]
    outcomes = [row["outcome"] for row in route_rows]
    selected_q = [float(row["selected_q_before"]) for row in route_rows]
    saved = []

    def finish(name):
        path = output_dir / name
        plt.tight_layout()
        plt.savefig(path, dpi=150)
        plt.close()
        saved.append(path)

    plt.figure(figsize=(10, 5))
    route_names = sorted(set(routes))
    route_codes = {name: i for i, name in enumerate(route_names)}
    plt.scatter(decisions, [route_codes[r] for r in routes])
    plt.yticks(list(route_codes.values()), route_names)
    plt.xlabel("Branching decision (event order)")
    plt.ylabel("Chosen destination")
    plt.title("Branch Choices Across Decisions")
    plt.grid(True, alpha=0.3)
    finish("route_selection.png")

    plt.figure(figsize=(10, 5))
    plt.plot(decisions, selected_q, marker="o")
    plt.xlabel("Branching decision (event order)")
    plt.ylabel("Q-value of chosen route before decision")
    plt.title("Chosen Route Q-value Across Attempts")
    plt.grid(True, alpha=0.3)
    finish("selected_q_values.png")

    plt.figure(figsize=(10, 5))
    plt.scatter(decisions, [OUTCOME_CODES.get(o, -1) for o in outcomes])
    plt.yticks([0, 1, 2], ["BLOCKED", "DETECTED", "NOT_DETECTED"])
    plt.xlabel("Branching decision (event order)")
    plt.ylabel("Defense outcome of route transition")
    plt.title("Defense Outcome Across Attempts")
    plt.grid(True, alpha=0.3)
    finish("defense_outcomes.png")

    return saved


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    paths = plot_attack_evolution(
        args[0] if args else DEFAULT_INPUT,
        args[1] if len(args) > 1 else None,
    )
    for path in paths:
        print(f"Saved {path}")


if __name__ == "__main__":
    main()
