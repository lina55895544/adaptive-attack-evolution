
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
from src.scenarios import get_scenario
from src.session import DEFAULT_ALPHA, DEFAULT_GAMMA, ROUTE_NODE, run_session


DEFAULT_Q_TABLE = "outputs/training_multiscenario/q_table.json"
DEFAULT_OUTPUT_DIR = "outputs/attack_evolution_closed_loop"

DECISION_FIELDS = [
    "attempt",
    "step",
    "scenario",
    "from_node",
    "to_node",
    "state_previous_outcome",
    "state_steps",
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
]

SUMMARY_FIELDS = [
    "attempt",
    "scenario",
    "route_choice",
    "route_outcome",
    "final_node",
    "terminal_reason",
    "steps",
    "total_reward",
    "reached_database",
    "prior_route_feedback",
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
        "step": event["step"],
        "scenario": event["scenario"],
        "from_node": event["from_node"],
        "to_node": event["to_node"],
        "state_previous_outcome": event["state"]["previous_outcome"],
        "state_steps": event["state"]["steps"],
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
):
    """Run repeated attempts against one scenario and write the logs.

    The attempts are executed by ``src.session.run_session``. This function
    only validates inputs, writes files and maps events to the CSV layout.
    The source Q-table is only read. The updated table is written to
    ``output_dir/q_table_evolved.json``.
    """
    if attempts < 1:
        raise ValueError("attempts must be at least 1")

    if max_steps < 1:
        raise ValueError("max_steps must be at least 1")

    # Raises ValueError for unknown scenario names.
    get_scenario(scenario_name)

    q_path = Path(q_table_path)
    if not q_path.is_file():
        raise FileNotFoundError(
            f"Q-table not found: {q_path}. Train the agent first."
        )

    output_path = Path(output_dir)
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
    )
    agent.load(q_path)

    session = run_session(
        agent,
        scenario_name,
        attempts=attempts,
        seed=seed,
        max_steps=max_steps,
        learn=learn,
        run_id=f"attack-{scenario_name}-seed{seed}",
        policy_name="trained Q-learning (greedy)",
    )

    records = [
        decision_record(event)
        for event in session.events
        if event["event_type"] == "decision"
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

    agent.save(evolved_q_path)

    run_config = {
        "scenario_name": scenario_name,
        "attempts": attempts,
        "seed": seed,
        "max_steps": max_steps,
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
        learn=not args.no_learn,
        scenario_aware=not args.scenario_agnostic,
    )


if __name__ == "__main__":
    main()
