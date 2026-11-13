"""Survey route changes across saved tables, seeds and scenarios.

For each saved trained table (seeds x scenario-aware/agnostic) and each
scenario, run one greedy session with learning on, then classify the strategy
changes with ``src.strategy.analyse_strategy``. The output records what the
policy actually did; nothing is forced.

Usage:
    python -m src.route_survey --attempts 200
Writes outputs/experiments/extended_runs/route_change_survey/
    summary.csv           one row per table x scenario
    strategy_changes.csv  one row per recorded strategy change
"""

import argparse
import csv
from collections import Counter
from pathlib import Path

from src.q_learning_agent import QLearningAgent
from src.scenarios import ALL_SCENARIOS
from src.session import run_session
from src.strategy import analyse_strategy
from src.network_model import TOPOLOGY_V1, TOPOLOGY_V3_FAMILY
from src.provenance import validate_q_metadata

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = "outputs/experiments/extended_runs/route_change_survey"
SEEDS = [42, 123, 2026]
VARIANTS = [
    ("training_scenario_aware", True, "full"),
    ("training_scenario_agnostic", False, "full"),
    ("training_feedback_ablation", True, "feedback_ablation"),
]
SCENARIOS = ["a_strong_b_weak", "b_strong_a_weak", "a_very_strong", "b_very_strong"]


def survey(attempts=200, seeds=SEEDS, scenarios=SCENARIOS, experiments_root=None,
           topology_id=TOPOLOGY_V1, sensor_c_enabled=False,
           sensor_c_detect_prob=0.5, sensor_c_block_prob=0.2):
    root = Path(experiments_root) if experiments_root else PROJECT_ROOT / "outputs" / "experiments"
    summary_rows, change_rows = [], []

    for seed in seeds:
        for variant, aware, feedback_mode in VARIANTS:
            table = root / f"seed_{seed}" / variant / "q_table.json"
            if not table.is_file():
                continue
            for scenario in scenarios:
                if scenario not in ALL_SCENARIOS:
                    raise ValueError(f"Unknown scenario: {scenario}")
                agent = QLearningAgent(alpha=0.1, gamma=0.95, epsilon=0.0,
                                       epsilon_min=0.0, seed=seed, scenario_aware=aware,
                                       feedback_mode=feedback_mode,
                                       collapse_defense_state=(topology_id in TOPOLOGY_V3_FAMILY))
                validate_q_metadata(
                    table, topology_id=topology_id,
                    sensor_c_enabled=sensor_c_enabled,
                    sensor_c_detect_prob=sensor_c_detect_prob,
                    sensor_c_block_prob=sensor_c_block_prob,
                    feedback_mode=feedback_mode,
                )
                agent.load(table)
                result = run_session(
                    agent, scenario, attempts=attempts, seed=seed, learn=True,
                    run_id=f"survey-{variant}-{scenario}-seed{seed}",
                    policy_name=f"trained Q-learning ({variant})",
                    topology_id=topology_id,
                    sensor_c_enabled=sensor_c_enabled,
                    sensor_c_detect_prob=sensor_c_detect_prob,
                    sensor_c_block_prob=sensor_c_block_prob,
                )
                analysis = analyse_strategy(result.events)
                routes = Counter(r["choice"] for r in analysis["routes"])
                counts = analysis["counts"]
                summary_rows.append({
                    "seed": seed,
                    "table": variant,
                    "topology_id": topology_id,
                    "feedback_mode": feedback_mode,
                    "sensor_c_enabled": sensor_c_enabled,
                    "sensor_c_detect_prob": sensor_c_detect_prob if sensor_c_enabled else "",
                    "sensor_c_block_prob": sensor_c_block_prob if sensor_c_enabled else "",
                    "scenario": scenario,
                    "attempts": attempts,
                    "routes_first_choice": ";".join(f"{k}={v}" for k, v in sorted(routes.items())),
                    "final_route": analysis["routes"][-1]["choice"] if analysis["routes"] else "",
                    "route_changes": len(analysis["route_changes"]),
                    "learned_route_changes": sum(1 for c in analysis["route_changes"] if c["learned"]),
                    "preferred_action_changes": counts["preferred_action_changed"],
                    "tie_break_changes": counts["tie_break_change"],
                    "unexplained_changes": counts["unexplained_choice_change"],
                    "q_updates": counts["value_updates"],
                    "attempts_with_block": sum(1 for s in result.summaries
                                               if s["blocked_transitions"] > 0),
                    "blocked_transitions": sum(s["blocked_transitions"]
                                                for s in result.summaries),
                    "reached_database": sum(1 for s in result.summaries if s["reached_database"]),
                })
                for change in analysis["changes"]:
                    change_rows.append({
                        "seed": seed,
                        "table": variant,
                        "topology_id": topology_id,
                        "feedback_mode": feedback_mode,
                        "scenario": scenario,
                        "attempt": change["attempt"],
                        "node": change["node"],
                        "kind": change["kind"],
                        "previous_choice": change["previous_choice"],
                        "choice": change["choice"],
                        "previous_preferred": change["previous_preferred"],
                        "preferred": change["preferred"],
                    })
    return summary_rows, change_rows


def _write(path, rows):
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--attempts", type=int, default=200)
    parser.add_argument("--output-dir", default=DEFAULT_OUTPUT)
    parser.add_argument("--topology", choices=["aae_v1", "aae_v2", "aae_v3", "aae_v3_r2"], default=TOPOLOGY_V1)
    parser.add_argument("--experiments-root", default=None)
    parser.add_argument("--sensor-c", action="store_true")
    parser.add_argument("--sensor-c-detect-prob", type=float, default=0.5)
    parser.add_argument("--sensor-c-block-prob", type=float, default=0.2)
    args = parser.parse_args(argv)

    summary, changes = survey(
        attempts=args.attempts, experiments_root=args.experiments_root,
        topology_id=args.topology, sensor_c_enabled=args.sensor_c,
        sensor_c_detect_prob=args.sensor_c_detect_prob,
        sensor_c_block_prob=args.sensor_c_block_prob,
    )
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    _write(out / "summary.csv", summary)
    _write(out / "strategy_changes.csv", changes)
    print(f"Survey rows: {len(summary)}; recorded strategy changes: {len(changes)}")
    print(f"Saved to {out}")


if __name__ == "__main__":
    main()
