"""Audit the scenario-aware Q-table on held-out scenarios.

For each scenario this script replays the same evaluation episodes that
``src.evaluate_agent.evaluate_policy`` uses (environment seed = seed + episode),
with the greedy Q-learning policy and with the Random baseline. For every
decision it records:

* whether the state key is present in the loaded table,
* the Q-values of the available actions,
* whether all of them are zero,
* whether the maximum is tied.

It also checks whether the two policies make identical choices in every episode,
which is the condition for identical scores.

Usage:
    python -m src.audit_scenario_keys
Writes outputs/audits/scenario_key_audit/ (decisions.csv, summary.csv, report.txt).
"""

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

from src.baseline_policy import RandomBaselinePolicy
from src.q_learning_agent import QLearningAgent
from src.simulation_environment import SimulationEnvironment

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TABLE = "outputs/training_multiscenario/q_table.json"
DEFAULT_OUTPUT = "outputs/audits/scenario_key_audit"
HELD_OUT = ["a_very_strong", "b_very_strong", "weak_both", "tightening"]
CONTROL = ["a_strong_b_weak"]


def _episode(policy, scenario, episode_number, max_steps, record=None, table=None):
    env = SimulationEnvironment(max_steps=max_steps, scenario_name=scenario,
                                seed=42 + episode_number)
    state = env.reset()
    actions_taken = []
    while state.episode_status == "active":
        actions = env.available_actions()
        if not actions:
            break
        if isinstance(policy, QLearningAgent) and record is not None:
            key = policy.state_key(state)
            q_values = policy.get_q_values(state, actions)
            values = list(q_values.values())
            best = max(values)
            tied = sum(1 for v in values if v == best) > 1
            record.append({
                "scenario": scenario,
                "episode": episode_number,
                "state_key": json.dumps(list(key)),
                "key_in_table": any(k[0] == key for k in table),
                "actions": "|".join(actions),
                "q_values": json.dumps({a: round(v, 6) for a, v in q_values.items()}),
                "all_zero": all(v == 0.0 for v in values),
                "tied_maximum": tied,
            })
        action = policy.select_action(state, actions, training=False) \
            if isinstance(policy, QLearningAgent) else policy.select_action(state, actions)
        actions_taken.append(action)
        state, _ = env.step(action)
    return state.current_node, actions_taken


def audit(table_path=DEFAULT_TABLE, scenarios=None, episodes=1000, seed=42, max_steps=10):
    agent = QLearningAgent(seed=seed, scenario_aware=True)
    agent.load(table_path)
    table = agent.q_table
    scenarios = scenarios or (HELD_OUT + CONTROL)

    decisions, summary = [], []
    for scenario in scenarios:
        q_agent = QLearningAgent(seed=seed, scenario_aware=True)
        q_agent.load(table_path)
        random_policy = RandomBaselinePolicy(seed=seed)

        record = []
        identical = 0
        q_success = random_success = 0
        for episode in range(1, episodes + 1):
            q_end, q_actions = _episode(q_agent, scenario, episode, max_steps,
                                        record=record, table=table)
            r_end, r_actions = _episode(random_policy, scenario, episode, max_steps)
            identical += q_actions == r_actions
            q_success += q_end == "database"
            random_success += r_end == "database"
        decisions.extend(record)

        keys_in_table = sum(1 for r in record if r["key_in_table"])
        summary.append({
            "scenario": scenario,
            "role": "held-out" if scenario in HELD_OUT else "training (control)",
            "table_has_scenario_keys": any(k[0][0] == scenario for k in table),
            "decisions": len(record),
            "decisions_with_key_in_table": keys_in_table,
            "decisions_all_zero": sum(r["all_zero"] for r in record),
            "decisions_tied_maximum": sum(r["tied_maximum"] for r in record),
            "episodes": episodes,
            "episodes_identical_choices": identical,
            "q_learning_success_pct": round(q_success / episodes * 100, 2),
            "random_success_pct": round(random_success / episodes * 100, 2),
            "distinct_state_keys": len({r["state_key"] for r in record}),
        })
    return table, decisions, summary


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
    parser.add_argument("--table", default=DEFAULT_TABLE)
    parser.add_argument("--episodes", type=int, default=1000)
    parser.add_argument("--output-dir", default=DEFAULT_OUTPUT)
    args = parser.parse_args(argv)

    table, decisions, summary = audit(args.table, episodes=args.episodes)
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    _write(out / "decisions.csv", decisions)
    _write(out / "summary.csv", summary)

    names = Counter(k[0][0] for k in table)
    lines = [
        f"Table: {args.table}",
        f"Entries: {len(table)}; entries per scenario name in keys: {dict(names)}",
        "",
    ]
    for row in summary:
        lines.append(
            f"{row['scenario']} ({row['role']}): table has its keys = {row['table_has_scenario_keys']}; "
            f"decisions with key in table {row['decisions_with_key_in_table']}/{row['decisions']}; "
            f"all-zero {row['decisions_all_zero']}; tied max {row['decisions_tied_maximum']}; "
            f"episodes with identical choices to Random {row['episodes_identical_choices']}/{row['episodes']}; "
            f"success Q-learning {row['q_learning_success_pct']}% vs Random {row['random_success_pct']}%"
        )
    (out / "report.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"Saved to {out}")


if __name__ == "__main__":
    main()
