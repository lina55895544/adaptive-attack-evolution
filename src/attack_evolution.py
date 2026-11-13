
"""Repeated-attempt attack evolution in the isolated simulation.

Terminology
-----------
* Attempt: one independent simulation episode with a new environment
  (new defense seed). It starts at the attacker node and ends when the
  simulation terminates (blocked, database reached, dead end or max steps).
* Decision: one action chosen by the agent inside an attempt.
* Persistent learning: the Q-table, which is carried from one attempt to the
  next and saved at the end of the run.

Closed loop, per decision
-------------------------
1. The agent builds the state key from the live simulation state, the same
   key the training run used (see ``QLearningAgent.state_key``).
2. It greedily selects an action from its Q-values (no exploration).
3. The simulation executes the transition and the defense decides its outcome.
4. The reward is computed by ``src.rewards.transition_reward``.
5. The Q-value of the chosen action in that state is updated. If the
   transition was BLOCKED, the attempt is terminal, so the update uses
   target = reward (no bootstrapping).
6. The next attempt starts from a fresh environment and, because the Q-table
   was updated, its decision at the same state uses the new values.

``prior_feedback`` in the log records the outcome of the previous attempt's
transition taken from the same decision state. It is recorded for analysis
and is not a separate input to the policy: the feedback reaches the policy
only through the updated Q-values.

Set ``learn=False`` to replay the trained policy without any update.
"""

import argparse
import csv
import hashlib
import json
from pathlib import Path

from src.q_learning_agent import QLearningAgent
from src.network_model import TOPOLOGY_V1, TOPOLOGY_V3_FAMILY, topology_fingerprint
from src.provenance import validate_q_metadata, write_q_metadata
from src.scenarios import get_scenario
from src.session import DEFAULT_ALPHA, DEFAULT_GAMMA, ROUTE_NODE, run_session
from src.timeline import decision_events


DEFAULT_Q_TABLE = "outputs/training_multiscenario/q_table.json"
DEFAULT_OUTPUT_DIR = "outputs/attack_evolution_closed_loop"

DECISION_FIELDS = [
    "run_id",
    "attempt_id",
    "decision_id",
    "event_id",
    "sequence_number",
    "simulation_timestamp",
    "attempt",
    "step",
    "scenario",
    "from_node",
    "to_node",
    "state_defense_mode",
    "state_progress_steps",
    "prior_feedback",
    "available_actions",
    "q_values_before",
    "selected_q_before",
    "outcome",
    "detected",
    "transition_allowed",
    "reward",
    "q_after",
    "episode_status",
    "terminal_reason",
    "decision_count",
    "progress_steps",
    "blocked_transitions",
]

SUMMARY_FIELDS = [
    "attempt",
    "attempt_id",
    "scenario",
    "route_choice",
    "route_outcome",
    "final_node",
    "terminal_reason",
    "steps",
    "total_reward",
    "reached_database",
    "prior_route_feedback",
    "decision_count",
    "progress_steps",
    "blocked_transitions",
    "topology_id",
]


def _file_sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as file:
        for block in iter(lambda: file.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


def decision_record(event):
    """Map a recorded decision event to a row of attempt_log.csv."""
    return {
        "attempt": event["attempt"],
        "run_id": event["run_id"],
        "attempt_id": event["attempt_id"],
        "decision_id": event["decision_id"],
        "event_id": event["event_id"],
        "sequence_number": event["sequence_number"],
        "simulation_timestamp": event["simulation_timestamp"],
        "step": event["step"],
        "scenario": event["scenario"],
        "from_node": event["from_node"],
        "to_node": event["to_node"],
        "state_defense_mode": event["state"].get("defense_mode"),
        "state_progress_steps": event["state"].get("progress_steps"),
        "prior_feedback": event["prior_feedback"],
        "available_actions": "|".join(event["available_actions"]),
        "q_values_before": json.dumps(event["q_values_before"], sort_keys=True),
        "selected_q_before": event["selected_q_before"],
        "outcome": event["outcome"],
        "detected": event["detected"],
        "transition_allowed": event["transition_allowed"],
        "reward": event["reward"],
        "q_after": event["q_after"],
        "episode_status": event["episode_status"],
        "terminal_reason": event["terminal_reason"],
        "decision_count": event["decision_count"],
        "progress_steps": event["progress_steps"],
        "blocked_transitions": int(event["outcome"] == "BLOCKED"),
    }


def run_attack_evolution(
    scenario_name="a_strong_b_weak",
    attempts=10,
    seed=42,
    q_table_path=DEFAULT_Q_TABLE,
    output_dir=DEFAULT_OUTPUT_DIR,
    max_steps=10,
    learn=True,
    scenario_aware=True,
    alpha=DEFAULT_ALPHA,
    gamma=DEFAULT_GAMMA,
    topology_id=TOPOLOGY_V1,
    max_decisions=None,
    sensor_c_enabled=False,
    sensor_c_detect_prob=0.5,
    sensor_c_block_prob=0.2,
    feedback_mode="full",
    adaptive_replanning=False,
    avoid_blocked_edges=True,
):
    """Run repeated attempts against one scenario and write the logs.

    The attempts are executed by ``src.session.run_session``. This function
    only validates inputs, writes files and maps events to the CSV layout.
    The source Q-table is only read. The updated table is written to
    ``output_dir/q_table_evolved.json``.
    """
    if attempts < 1:
        raise ValueError("attempts must be at least 1")

    cap = max_decisions if max_decisions is not None else max_steps
    if cap < 1:
        raise ValueError("max_decisions must be at least 1")

    # Raises ValueError for unknown scenario names.
    get_scenario(scenario_name)

    q_path = Path(q_table_path)
    if not q_path.is_file():
        raise FileNotFoundError(
            f"Q-table not found: {q_path}. Train the agent first."
        )
    validate_q_metadata(
        q_path, topology_id=topology_id, sensor_c_enabled=sensor_c_enabled,
        sensor_c_detect_prob=sensor_c_detect_prob,
        sensor_c_block_prob=sensor_c_block_prob, feedback_mode=feedback_mode,
    )

    if adaptive_replanning and output_dir == DEFAULT_OUTPUT_DIR:
        output_path = Path("outputs/experiments_aae_adaptive_replanning_v1") / f"seed_{seed}" / scenario_name
    else:
        output_path = Path(output_dir)
    if adaptive_replanning and output_path.exists() and any(output_path.iterdir()):
        raise FileExistsError(
            f"Adaptive replanning output already exists: {output_path}. "
            "Choose a new versioned output directory to preserve prior results."
        )
    evolved_q_path = output_path / "q_table_evolved.json"

    if evolved_q_path.resolve() == q_path.resolve():
        raise ValueError(
            "output_dir would overwrite the source Q-table. "
            "Choose a different output_dir."
        )

    output_path.mkdir(parents=True, exist_ok=True)

    # Exploration is off: the attacker exploits what it has learned.
    agent = QLearningAgent(
        alpha=alpha,
        gamma=gamma,
        epsilon=0.0,
        epsilon_min=0.0,
        seed=seed,
        scenario_aware=scenario_aware,
        feedback_mode=feedback_mode,
        collapse_defense_state=(topology_id in TOPOLOGY_V3_FAMILY),
    )
    agent.load(q_path)

    session = run_session(
        agent,
        scenario_name,
        attempts=attempts,
        seed=seed,
        max_decisions=cap,
        learn=learn,
        run_id=f"attack-{scenario_name}-seed{seed}",
        policy_name=("Q-learning with feedback-driven replanning" if adaptive_replanning
                     else "trained Q-learning (greedy)"),
        topology_id=topology_id,
        sensor_c_enabled=sensor_c_enabled,
        sensor_c_detect_prob=sensor_c_detect_prob,
        sensor_c_block_prob=sensor_c_block_prob,
        adaptive_replanning=adaptive_replanning,
        avoid_blocked_edges=avoid_blocked_edges,
    )

    records = [
        decision_record(event)
        for event in decision_events(session.events)
    ]
    summaries = session.summaries

    with (output_path / "attempt_log.csv").open(
        "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(file, fieldnames=DECISION_FIELDS)
        writer.writeheader()
        writer.writerows(records)

    with (output_path / "attempt_summary.csv").open(
        "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(file, fieldnames=SUMMARY_FIELDS)
        writer.writeheader()
        writer.writerows(summaries)

    with (output_path / "events.json").open("w", encoding="utf-8") as file:
        json.dump(session.events, file, indent=2, ensure_ascii=False)

    agent.save(evolved_q_path)
    write_q_metadata(
        evolved_q_path, topology_id=topology_id,
        sensor_c_enabled=bool(sensor_c_enabled and topology_id in TOPOLOGY_V3_FAMILY),
        sensor_c_detect_prob=sensor_c_detect_prob,
        sensor_c_block_prob=sensor_c_block_prob,
        feedback_mode=feedback_mode,
    )

    run_config = {
        "scenario_name": scenario_name,
        "attempts": attempts,
        "seed": seed,
        "max_steps": max_steps,
        "max_decisions": cap,
        "topology_id": topology_id,
        "experiment_version": topology_id,
        "topology_fingerprint": topology_fingerprint(topology_id),
        "sensor_c_enabled": bool(sensor_c_enabled and topology_id in TOPOLOGY_V3_FAMILY),
        "sensor_c_detect_prob": sensor_c_detect_prob if sensor_c_enabled else None,
        "sensor_c_block_prob": sensor_c_block_prob if sensor_c_enabled else None,
        "feedback_mode": feedback_mode,
        "model_variant": (
            "aae_v3_r2_adaptive_replanning_v1" if adaptive_replanning
            else "q_learning_baseline"
        ),
        "adaptive_replanning": bool(adaptive_replanning),
        "avoid_blocked_edges": bool(adaptive_replanning and avoid_blocked_edges),
        "event_schema_version": 2,
        "learn": learn,
        "scenario_aware": scenario_aware,
        "alpha": alpha,
        "gamma": gamma,
        "source_q_table": q_path.name,
        "source_q_table_sha256": _file_sha256(q_path),
        "evolved_q_table": evolved_q_path.name,
    }

    with (output_path / "run_config.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(run_config, file, indent=2)

    print(f"Attempt log saved to: {output_path / 'attempt_log.csv'}")
    print(f"Attempt summary saved to: {output_path / 'attempt_summary.csv'}")
    print(f"Evolved Q-table saved to: {evolved_q_path}")

    return records


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Run repeated attempts with a learning attacker."
    )
    parser.add_argument("--scenario", default="a_strong_b_weak")
    parser.add_argument("--attempts", type=int, default=10)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--q-table", default=DEFAULT_Q_TABLE)
    parser.add_argument("--output-dir", default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--max-steps", type=int, default=10)
    parser.add_argument("--topology", choices=["aae_v1", "aae_v2", "aae_v3", "aae_v3_r2"], default="aae_v1")
    parser.add_argument("--sensor-c", action="store_true")
    parser.add_argument("--sensor-c-detect-prob", type=float, default=0.5)
    parser.add_argument("--sensor-c-block-prob", type=float, default=0.2)
    parser.add_argument("--feedback-mode", choices=["full", "feedback_ablation"], default="full")
    parser.add_argument("--adaptive-replanning", action="store_true",
                        help="Use the versioned feedback-driven route replanner.")
    parser.add_argument(
        "--no-learn",
        action="store_true",
        help="Replay the trained policy without updating Q-values",
    )
    parser.add_argument(
        "--scenario-agnostic",
        action="store_true",
        help="Use a Q-table trained with --scenario-agnostic",
    )
    args = parser.parse_args(argv)

    run_attack_evolution(
        scenario_name=args.scenario,
        attempts=args.attempts,
        seed=args.seed,
        q_table_path=args.q_table,
        output_dir=args.output_dir,
        max_steps=args.max_steps,
        topology_id=args.topology,
        sensor_c_enabled=args.sensor_c,
        sensor_c_detect_prob=args.sensor_c_detect_prob,
        sensor_c_block_prob=args.sensor_c_block_prob,
        feedback_mode=args.feedback_mode,
        adaptive_replanning=args.adaptive_replanning,
        learn=not args.no_learn,
        scenario_aware=not args.scenario_agnostic,
    )


if __name__ == "__main__":
    main()
