"""Run the full experiment pipeline for one or more seeds.

For each seed this script writes, under ``<output-dir>/seed_<seed>/``:

* ``training_scenario_aware/``      Q-table and logs, scenario-aware state keys
* ``training_scenario_agnostic/``   Q-table and logs, shared state keys
* ``attack_evolution/<scenario>/``  repeated attempts using the scenario-aware table
* ``evaluation_held_out/``          Q-learning (both tables), Random, Fixed on held-out scenarios
* ``evaluation_in_distribution/``   the same policies on the training scenarios (control)
* ``evaluation_held_out/plots/``    bar charts of the held-out comparison
* ``attack_evolution/<scenario>/*.png``  route, Q-value and outcome charts
* ``manifest.json``                 configuration, file list and SHA-256 hashes

Usage:
    python -m src.run_experiments --seeds 42 123 2026
"""

import argparse
import hashlib
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

from src.attack_evolution import run_attack_evolution
from src.evaluate_agent import run_full_evaluation
from src.plot_attack_evolution import plot_attack_evolution
from src.plot_evaluation import plot_evaluation
from src.scenarios import TRAIN_SCENARIOS
from src.training import train_agent


DEFAULT_OUTPUT_DIR = "outputs/experiments"
DEFAULT_SEEDS = [42, 123, 2026]
ATTACK_SCENARIOS = ["a_strong_b_weak", "b_strong_a_weak"]


def _sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as file:
        for block in iter(lambda: file.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


def run_seed(
    seed,
    output_root,
    episodes=1000,
    eval_episodes=1000,
    attack_attempts=50,
    max_steps=10,
):
    """Run every experiment for one seed and write its manifest."""
    seed_dir = Path(output_root) / f"seed_{seed}"
    seed_dir.mkdir(parents=True, exist_ok=True)

    aware_dir = seed_dir / "training_scenario_aware"
    agnostic_dir = seed_dir / "training_scenario_agnostic"
    aware_q = aware_dir / "q_table.json"
    agnostic_q = agnostic_dir / "q_table.json"

    train_agent(
        episodes=episodes,
        max_steps=max_steps,
        seed=seed,
        output_dir=str(aware_dir),
        scenario_aware=True,
    )
    train_agent(
        episodes=episodes,
        max_steps=max_steps,
        seed=seed,
        output_dir=str(agnostic_dir),
        scenario_aware=False,
    )

    for scenario in ATTACK_SCENARIOS:
        run_attack_evolution(
            scenario_name=scenario,
            attempts=attack_attempts,
            seed=seed,
            q_table_path=str(aware_q),
            output_dir=str(seed_dir / "attack_evolution" / scenario),
            max_steps=max_steps,
        )

    run_full_evaluation(
        q_table_path=str(aware_q),
        agnostic_q_table_path=str(agnostic_q),
        output_dir=str(seed_dir / "evaluation_held_out"),
        episodes=eval_episodes,
        seed=seed,
        max_steps=max_steps,
    )

    run_full_evaluation(
        q_table_path=str(aware_q),
        agnostic_q_table_path=str(agnostic_q),
        output_dir=str(seed_dir / "evaluation_in_distribution"),
        episodes=eval_episodes,
        seed=seed,
        max_steps=max_steps,
        scenarios=list(TRAIN_SCENARIOS),
    )

    plot_evaluation(
        seed_dir / "evaluation_held_out" / "evaluation_results.csv",
        seed_dir / "evaluation_held_out" / "plots",
    )
    for scenario in ATTACK_SCENARIOS:
        plot_attack_evolution(seed_dir / "attack_evolution" / scenario / "attempt_log.csv")

    files = sorted(
        path for path in seed_dir.rglob("*")
        if path.is_file() and path.name != "manifest.json"
    )
    manifest = {
        "seed": seed,
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "python": platform.python_version(),
        "platform": sys.platform,
        "config": {
            "training_episodes": episodes,
            "evaluation_episodes": eval_episodes,
            "attack_attempts": attack_attempts,
            "attack_scenarios": ATTACK_SCENARIOS,
            "max_steps": max_steps,
            "evaluation_seed": seed,
            "training_seed": seed,
        },
        "files": {
            str(path.relative_to(seed_dir)).replace("\\", "/"): _sha256(path)
            for path in files
        },
    }

    with (seed_dir / "manifest.json").open("w", encoding="utf-8") as file:
        json.dump(manifest, file, indent=2)

    return seed_dir


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Run training, attack evolution and evaluation per seed."
    )
    parser.add_argument("--seeds", type=int, nargs="+", default=DEFAULT_SEEDS)
    parser.add_argument("--episodes", type=int, default=1000)
    parser.add_argument("--eval-episodes", type=int, default=1000)
    parser.add_argument("--attack-attempts", type=int, default=50)
    parser.add_argument("--max-steps", type=int, default=10)
    parser.add_argument("--output-dir", default=DEFAULT_OUTPUT_DIR)
    args = parser.parse_args(argv)

    for seed in args.seeds:
        seed_dir = run_seed(
            seed,
            args.output_dir,
            episodes=args.episodes,
            eval_episodes=args.eval_episodes,
            attack_attempts=args.attack_attempts,
            max_steps=args.max_steps,
        )
        print(f"Seed {seed} complete: {seed_dir}")


if __name__ == "__main__":
    main()
