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

import networkx as nx

from src.attack_evolution import run_attack_evolution
from src.evaluate_agent import run_full_evaluation
from src.plot_attack_evolution import plot_attack_evolution
from src.plot_evaluation import plot_evaluation
from src.scenarios import TRAIN_SCENARIOS
from src.training import train_agent
from src.network_model import (TOPOLOGY_V2, TOPOLOGY_V3, TOPOLOGY_V3_R2,
                               TOPOLOGY_V3_FAMILY, build_network, topology_fingerprint)


DEFAULT_OUTPUT_DIR = "outputs/experiments_v2"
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
    topology_id=TOPOLOGY_V2,
    sensor_c_enabled=False,
    sensor_c_detect_prob=0.5,
    sensor_c_block_prob=0.2,
):
    """Run every experiment for one seed and write its manifest."""
    seed_dir = Path(output_root) / f"seed_{seed}"
    if seed_dir.exists():
        raise FileExistsError(
            f"Experiment output already exists: {seed_dir}. Choose a new output directory "
            "to preserve the recorded run."
        )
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
        topology_id=topology_id,
        sensor_c_enabled=sensor_c_enabled,
        sensor_c_detect_prob=sensor_c_detect_prob,
        sensor_c_block_prob=sensor_c_block_prob,
    )
    train_agent(
        episodes=episodes,
        max_steps=max_steps,
        seed=seed,
        output_dir=str(agnostic_dir),
        scenario_aware=False,
        topology_id=topology_id,
        sensor_c_enabled=sensor_c_enabled,
        sensor_c_detect_prob=sensor_c_detect_prob,
        sensor_c_block_prob=sensor_c_block_prob,
    )
    ablation_q = None
    if topology_id in TOPOLOGY_V3_FAMILY:
        ablation_dir = seed_dir / "training_feedback_ablation"
        ablation_q = ablation_dir / "q_table.json"
        train_agent(
            episodes=episodes, max_steps=max_steps, seed=seed,
            output_dir=str(ablation_dir), scenario_aware=True,
            topology_id=topology_id, sensor_c_enabled=sensor_c_enabled,
            sensor_c_detect_prob=sensor_c_detect_prob,
            sensor_c_block_prob=sensor_c_block_prob,
            feedback_mode="feedback_ablation",
        )

    for scenario in ATTACK_SCENARIOS:
        run_attack_evolution(
            scenario_name=scenario,
            attempts=attack_attempts,
            seed=seed,
            q_table_path=str(aware_q),
            output_dir=str(seed_dir / "attack_evolution" / scenario),
            max_steps=max_steps,
            topology_id=topology_id,
            sensor_c_enabled=sensor_c_enabled,
            sensor_c_detect_prob=sensor_c_detect_prob,
            sensor_c_block_prob=sensor_c_block_prob,
        )
        run_attack_evolution(
            scenario_name=scenario,
            attempts=attack_attempts,
            seed=seed,
            q_table_path=str(aware_q),
            output_dir=str(seed_dir / "attack_evolution_frozen" / scenario),
            max_steps=max_steps,
            learn=False,
            topology_id=topology_id,
            sensor_c_enabled=sensor_c_enabled,
            sensor_c_detect_prob=sensor_c_detect_prob,
            sensor_c_block_prob=sensor_c_block_prob,
        )

    run_full_evaluation(
        q_table_path=str(aware_q),
        agnostic_q_table_path=str(agnostic_q),
        output_dir=str(seed_dir / "evaluation_held_out"),
        episodes=eval_episodes,
        seed=seed,
        max_steps=max_steps,
        topology_id=topology_id,
        sensor_c_enabled=sensor_c_enabled,
        sensor_c_detect_prob=sensor_c_detect_prob,
        sensor_c_block_prob=sensor_c_block_prob,
        ablation_q_table_path=str(ablation_q) if ablation_q else None,
    )

    run_full_evaluation(
        q_table_path=str(aware_q),
        agnostic_q_table_path=str(agnostic_q),
        output_dir=str(seed_dir / "evaluation_in_distribution"),
        episodes=eval_episodes,
        seed=seed,
        max_steps=max_steps,
        scenarios=list(TRAIN_SCENARIOS),
        topology_id=topology_id,
        sensor_c_enabled=sensor_c_enabled,
        sensor_c_detect_prob=sensor_c_detect_prob,
        sensor_c_block_prob=sensor_c_block_prob,
        ablation_q_table_path=str(ablation_q) if ablation_q else None,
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
            "max_decisions": max_steps,
            "topology_id": topology_id,
            "experiment_version": topology_id,
            "topology_fingerprint": topology_fingerprint(topology_id),
            "structural_simple_paths_attacker_to_database": len(list(
                nx.all_simple_paths(build_network(topology_id), "attacker", "database")
            )),
            "path_count_is_structural_only": True,
            "sensor_c_enabled": bool(sensor_c_enabled and topology_id in TOPOLOGY_V3_FAMILY),
            "sensor_c_detect_prob": sensor_c_detect_prob if sensor_c_enabled else None,
            "sensor_c_block_prob": sensor_c_block_prob if sensor_c_enabled else None,
            "sensor_probability_levels_are_sweep_settings": topology_id in TOPOLOGY_V3_FAMILY,
            "event_schema_version": 2,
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
    parser.add_argument("--max-steps", "--max-decisions", dest="max_steps", type=int, default=10)
    parser.add_argument("--topology", choices=["aae_v1", "aae_v2", "aae_v3", "aae_v3_r2"], default=TOPOLOGY_V2)
    parser.add_argument("--sensor-c-grid", choices=["all", "off", "low", "medium", "high"], default="all")
    parser.add_argument("--output-dir", default=None)
    args = parser.parse_args(argv)

    output_root = args.output_dir or (
        ("outputs/experiments_v3_r2" if args.topology == TOPOLOGY_V3_R2 else
         "outputs/experiments_v3" if args.topology == TOPOLOGY_V3 else DEFAULT_OUTPUT_DIR)
    )
    conditions = [("sensor_c_off", False, 0.5, 0.2)]
    if args.topology in TOPOLOGY_V3_FAMILY and args.sensor_c_grid in ("all", "low"):
        conditions.append(("sensor_c_low", True, 0.25, 0.10))
    if args.topology in TOPOLOGY_V3_FAMILY and args.sensor_c_grid in ("all", "medium"):
        conditions.append(("sensor_c_medium", True, 0.50, 0.20))
    if args.topology in TOPOLOGY_V3_FAMILY and args.sensor_c_grid in ("all", "high"):
        conditions.append(("sensor_c_high", True, 0.75, 0.40))
    if args.sensor_c_grid == "off":
        conditions = [conditions[0]]

    for condition, enabled, detect_prob, block_prob in conditions:
        condition_root = Path(output_root)
        if args.topology in TOPOLOGY_V3_FAMILY:
            condition_root = condition_root / condition
        for seed in args.seeds:
            seed_dir = run_seed(
                seed,
                condition_root,
                episodes=args.episodes,
                eval_episodes=args.eval_episodes,
                attack_attempts=args.attack_attempts,
                max_steps=args.max_steps,
                topology_id=args.topology,
                sensor_c_enabled=enabled,
                sensor_c_detect_prob=detect_prob,
                sensor_c_block_prob=block_prob,
            )
            print(f"{condition}: seed {seed} complete: {seed_dir}")


if __name__ == "__main__":
    main()
