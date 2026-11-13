"""Reproducible comparison for feedback-driven adaptive replanning v1.

The experiment reuses the existing aae_v3_r2 training tables and conditions.
Each policy writes to a new isolated output tree; historical training results
are read-only. Run with ``python -m src.run_adaptive_replanning_experiment``.
"""

import argparse
import csv
import json
from pathlib import Path

from src.attack_evolution import run_attack_evolution, _file_sha256
from src.baseline_policy import FixedBaselinePolicy, RandomBaselinePolicy
from src.network_model import TOPOLOGY_V3_R2, topology_fingerprint
from src.q_learning_agent import QLearningAgent
from src.session import run_session


DEFAULT_ROOT = Path("outputs/experiments_aae_adaptive_replanning_v1")
DEFAULT_SEEDS = (7, 42, 99, 123, 2026)
DEFAULT_ATTEMPTS = 40
SCENARIO = "a_strong_b_weak"


def _write_baseline(root, policy_name, policy, *, seed, attempts, max_decisions):
    output = root / f"seed_{seed}" / SCENARIO / policy_name
    output.mkdir(parents=True, exist_ok=False)
    result = run_session(
        policy, SCENARIO, attempts=attempts, seed=seed,
        max_decisions=max_decisions, learn=False,
        run_id=f"{policy_name}-{SCENARIO}-seed{seed}",
        policy_name=policy_name, topology_id=TOPOLOGY_V3_R2,
    )
    (output / "events.json").write_text(
        json.dumps(result.events, indent=2, ensure_ascii=False), encoding="utf-8",
    )
    with (output / "attempt_summary.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(result.summaries[0]))
        writer.writeheader()
        writer.writerows(result.summaries)
    (output / "run_config.json").write_text(json.dumps({
        "scenario_name": SCENARIO, "attempts": attempts, "seed": seed,
        "max_decisions": max_decisions, "topology_id": TOPOLOGY_V3_R2,
        "topology_fingerprint": topology_fingerprint(TOPOLOGY_V3_R2),
        "model_variant": policy_name, "learning": False,
        "source_q_table": None,
    }, indent=2), encoding="utf-8")
    return result.summaries


def _write_comparison(root, rows):
    fields = [
        "seed", "model_variant", "attempts", "successes", "success_rate",
        "mean_reward", "mean_decisions", "blocked_transitions", "capped_attempts",
    ]
    with (root / "comparison_summary.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def run_experiment(root=DEFAULT_ROOT, seeds=DEFAULT_SEEDS,
                   attempts=DEFAULT_ATTEMPTS, max_decisions=10):
    root = Path(root)
    if root.exists() and any(root.iterdir()):
        raise FileExistsError(f"Refusing to overwrite experiment results: {root}")
    root.mkdir(parents=True, exist_ok=True)
    comparison = []
    manifest = {
        "experiment_id": "aae_v3_r2_adaptive_replanning_v1",
        "scenario": SCENARIO,
        "topology_id": TOPOLOGY_V3_R2,
        "topology_fingerprint": topology_fingerprint(TOPOLOGY_V3_R2),
        "seeds": list(seeds), "attempts_per_seed_policy": attempts,
        "max_decisions": max_decisions,
        "sensor_c_enabled": False,
        "training_conditions": "Existing aae_v3_r2 sensor_c_off tables; no retraining.",
        "arms": {
            "q_learning_original": "full feedback, greedy Q-learning, no replanner",
            "adaptive_replanning_full": "full feedback, learning, blocked-edge avoidance",
            "adaptive_rule_only": "full trained Q frozen; temporary blocked-edge avoidance",
            "adaptive_feedback_ablation": "feedback-ablation Q table; no separate edge avoidance",
            "random": "random legal action baseline",
            "fixed": "fixed preference baseline",
        },
        "source_q_tables": {},
    }
    for seed in seeds:
        seed_root = Path("outputs/experiments_v3_r2/sensor_c_off") / f"seed_{seed}"
        q_full = seed_root / "training_scenario_aware" / "q_table.json"
        q_ablation = seed_root / "training_feedback_ablation" / "q_table.json"
        if not q_full.is_file() or not q_ablation.is_file():
            raise FileNotFoundError(f"Missing source training table for seed {seed}")
        manifest["source_q_tables"][str(seed)] = {
            "full": str(q_full), "full_sha256": _file_sha256(q_full),
            "feedback_ablation": str(q_ablation),
            "feedback_ablation_sha256": _file_sha256(q_ablation),
        }
        q_arms = (
            ("q_learning_original", q_full, "full", False, True, True),
            ("adaptive_replanning_full", q_full, "full", True, True, True),
            ("adaptive_rule_only", q_full, "full", True, False, True),
            ("adaptive_feedback_ablation", q_ablation, "feedback_ablation", True, True, False),
        )
        for arm, table, feedback_mode, adaptive, learn, avoid in q_arms:
            arm_root = root / f"seed_{seed}" / SCENARIO / arm
            run_attack_evolution(
                scenario_name=SCENARIO, attempts=attempts, seed=seed,
                q_table_path=str(table), output_dir=str(arm_root),
                max_steps=max_decisions, max_decisions=max_decisions,
                topology_id=TOPOLOGY_V3_R2, feedback_mode=feedback_mode,
                adaptive_replanning=adaptive, avoid_blocked_edges=avoid,
                learn=learn, scenario_aware=True,
            )
            summaries = list(csv.DictReader((arm_root / "attempt_summary.csv").open(encoding="utf-8")))
            comparison.append(_summarize(seed, arm, summaries))

        for arm, policy in (
            ("random", RandomBaselinePolicy(seed=seed)),
            ("fixed", FixedBaselinePolicy()),
        ):
            summaries = _write_baseline(
                root, arm, policy, seed=seed, attempts=attempts,
                max_decisions=max_decisions,
            )
            comparison.append(_summarize(seed, arm, summaries))

    _write_comparison(root, comparison)
    (root / "experiment_manifest.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8",
    )
    return comparison


def _summarize(seed, model_variant, summaries):
    total = len(summaries)
    successes = sum(str(row["reached_database"]).lower() == "true" for row in summaries)
    decisions = [int(row.get("decision_count", row.get("steps", 0))) for row in summaries]
    rewards = [float(row["total_reward"]) for row in summaries]
    return {
        "seed": seed, "model_variant": model_variant, "attempts": total,
        "successes": successes, "success_rate": successes / total if total else 0.0,
        "mean_reward": sum(rewards) / total if total else 0.0,
        "mean_decisions": sum(decisions) / total if total else 0.0,
        "blocked_transitions": sum(int(row["blocked_transitions"]) for row in summaries),
        "capped_attempts": sum(row["terminal_reason"] == "max_decisions" for row in summaries),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default=str(DEFAULT_ROOT))
    parser.add_argument("--attempts", type=int, default=DEFAULT_ATTEMPTS)
    parser.add_argument("--max-decisions", type=int, default=10)
    parser.add_argument("--seeds", type=int, nargs="+", default=list(DEFAULT_SEEDS))
    args = parser.parse_args(argv)
    rows = run_experiment(args.output, tuple(args.seeds), args.attempts, args.max_decisions)
    print(f"Saved {len(rows)} comparison rows to {Path(args.output) / 'comparison_summary.csv'}")


if __name__ == "__main__":
    main()
