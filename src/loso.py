"""Leave-one-scenario-out (LOSO) evaluation over the three training scenarios.

Protocol, per held-out training scenario H and per training seed S:

1. Training uses only the other two training scenarios (``train_agent`` with an
   explicit ``scenarios`` list). Each fold starts from an empty Q-table. Nothing
   is loaded from an earlier run.
2. The trained table is saved to ``<output>/H/seed_S/<variant>/q_table.json``.
   Evaluation loads that file into a fresh agent, so the evaluated policy is the
   saved one and carries no state from training.
3. Every policy is evaluated on H only. Episode ``i`` uses environment seed
   ``S + i`` for every policy, so policies face the same defense draws.
4. The Random baseline uses seed S, as in ``src.evaluate_agent``.

What each row means
-------------------
* ``Q-learning (scenario-aware)``: the table has entries only for the two
  training scenarios. It cannot have learned values for H, so on H it is
  expected to behave like Random.
* ``Q-learning (scenario-agnostic)``: one table shared by all training
  scenarios, with no scenario in the key. This is the only variant that can
  transfer a learned route preference to H.

Two concepts are kept apart:

* Generalization to a held-out *training* scenario: this protocol (LOSO).
* Online adaptation: the agent learns while playing H from an empty table.
  See ``run_online_adaptation``. It is not generalization.

Route-invariant scenarios (both sensors identical) cannot differ in outcome
by route choice, so they are reported separately and carry no route claim.

Usage:
    python -m src.loso --seeds 42 123 2026
"""

import argparse
import csv
import json
import math
from pathlib import Path

from src.baseline_policy import FixedBaselinePolicy, RandomBaselinePolicy
from src.q_learning_agent import QLearningAgent
from src.scenarios import TRAIN_SCENARIOS, get_scenario
from src.session import run_session
from src.trace import run_traced_episode
from src.training import train_agent

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = "outputs/loso"
TRAINING_NAMES = list(TRAIN_SCENARIOS)
DEFAULT_SEEDS = [42, 123, 2026]

POLICY_NAMES = [
    "Q-learning (scenario-aware)",
    "Q-learning (scenario-agnostic)",
    "Random",
    "Fixed",
    "Always internal_server",
    "Always server_b",
]


class AlwaysRoute:
    """Diagnostic policy: always takes one named route when it is available."""

    def __init__(self, route):
        self.route = route

    def select_action(self, state, available_actions):
        return self.route if self.route in available_actions else available_actions[0]


def folds():
    """(held_out, training_list) for each training scenario."""
    return [(name, [other for other in TRAINING_NAMES if other != name])
            for name in TRAINING_NAMES]


def route_invariant(name):
    """True when the two sensors are identical, so the route cannot change outcomes."""
    sensors = get_scenario(name).sensors
    a, b = sensors["Sensor A"], sensors["Sensor B"]
    return (a.detect_prob, a.block_prob) == (b.detect_prob, b.block_prob)


def _load_agent(path, aware, seed):
    agent = QLearningAgent(alpha=0.1, gamma=0.95, epsilon=0.0, epsilon_min=0.0,
                           seed=seed, scenario_aware=aware)
    agent.load(path)
    return agent


def evaluate_episodes(policy, scenario, seed, episodes, max_steps=10):
    """Per-episode outcomes. Same environment seeds (seed + i) for every policy."""
    rows = []
    for episode in range(1, episodes + 1):
        trace = run_traced_episode(policy, scenario, seed=seed + episode, max_steps=max_steps)
        first_choice = next(
            (step["to_node"] for step in trace["steps"] if step["from_node"] == "web_server"),
            None,
        )
        rows.append({
            "success": trace["final_node"] == "database",
            "reward": trace["total_reward"],
            "route": first_choice,
        })
    return rows


def _summarize(rows):
    n = len(rows)
    routed = [r["route"] for r in rows if r["route"]]
    return {
        "episodes": n,
        "success_rate": round(sum(r["success"] for r in rows) / n * 100, 4),
        "average_reward": round(sum(r["reward"] for r in rows) / n, 6),
        "route_internal_share": round(routed.count("internal_server") / len(routed) * 100, 2)
        if routed else None,
        "route_server_b_share": round(routed.count("server_b") / len(routed) * 100, 2)
        if routed else None,
    }


def _paired_difference(rows_a, rows_b):
    """Mean per-episode difference in success (a minus b) and its standard error."""
    diffs = [int(a["success"]) - int(b["success"]) for a, b in zip(rows_a, rows_b)]
    n = len(diffs)
    mean = sum(diffs) / n
    var = sum((d - mean) ** 2 for d in diffs) / (n - 1) if n > 1 else 0.0
    return mean * 100, math.sqrt(var / n) * 100 if n > 1 else 0.0


def run_fold(held, train_list, seed, output_dir, train_episodes=1000, eval_episodes=1000,
             max_steps=10):
    """Train on ``train_list`` only, save tables, evaluate on ``held``."""
    fold_dir = Path(output_dir) / held / f"seed_{seed}"
    tables = {}
    for variant, aware in (("scenario_aware", True), ("scenario_agnostic", False)):
        train_agent(
            episodes=train_episodes,
            max_steps=max_steps,
            seed=seed,
            output_dir=str(fold_dir / variant),
            scenarios=train_list,
            scenario_aware=aware,
        )
        tables[variant] = fold_dir / variant / "q_table.json"

    aware_agent = _load_agent(tables["scenario_aware"], True, seed)
    agnostic_agent = _load_agent(tables["scenario_agnostic"], False, seed)
    # Only the agnostic table can carry a route preference to the held-out scenario.
    values = agnostic_agent.get_q_values(
        (held, "web_server", "NOT_DETECTED", 2), ["internal_server", "server_b"],
    )
    preferred_route = max(values, key=values.get) if any(values.values()) else ""

    policies = {
        "Q-learning (scenario-aware)": aware_agent,
        "Q-learning (scenario-agnostic)": agnostic_agent,
        "Random": RandomBaselinePolicy(seed=seed),
        "Fixed": FixedBaselinePolicy(),
        "Always internal_server": AlwaysRoute("internal_server"),
        "Always server_b": AlwaysRoute("server_b"),
    }

    results, per_episode = [], {}
    entries_for_held = sum(1 for key in aware_agent.q_table if key[0][0] == held)
    for name, policy in policies.items():
        rows = evaluate_episodes(policy, held, seed, eval_episodes, max_steps)
        per_episode[name] = rows
        results.append({
            "held_out": held,
            "train_seed": seed,
            "policy": name,
            "train_scenarios": "|".join(train_list),
            "route_invariant": route_invariant(held),
            "aware_table_entries_for_held_out": entries_for_held,
            "agnostic_preferred_route_at_web_server": preferred_route,
            **_summarize(rows),
        })
    return results, per_episode


def run_loso(seeds=DEFAULT_SEEDS, output_dir=DEFAULT_OUTPUT, train_episodes=1000,
             eval_episodes=1000, max_steps=10):
    all_results, paired, diagnostics = [], [], []
    for held, train_list in folds():
        for seed in seeds:
            results, per_episode = run_fold(
                held, train_list, seed, output_dir,
                train_episodes=train_episodes, eval_episodes=eval_episodes,
                max_steps=max_steps,
            )
            all_results.extend(results)
            for other in ["Random", "Fixed", "Always internal_server", "Always server_b"]:
                for variant in ["Q-learning (scenario-agnostic)", "Q-learning (scenario-aware)"]:
                    diff, se = _paired_difference(per_episode[variant], per_episode[other])
                    paired.append({
                        "held_out": held,
                        "train_seed": seed,
                        "comparison": f"{variant} minus {other}",
                        "difference_pct_points": round(diff, 4),
                        "standard_error": round(se, 4),
                        "route_invariant": route_invariant(held),
                    })
    return all_results, paired


def _write(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def online_adaptation(scenario, seed, attempts=200, max_steps=10):
    """Learning while playing the scenario from an empty table. Not generalization."""
    agent = QLearningAgent(alpha=0.1, gamma=0.95, epsilon=0.0, epsilon_min=0.0,
                           seed=seed, scenario_aware=True)
    result = run_session(agent, scenario, attempts=attempts, seed=seed, learn=True,
                         max_steps=max_steps, run_id=f"online-{scenario}-{seed}")
    routes = [s for s in result.summaries if s["route_choice"]]
    half = len(routes) // 2
    first = [s["route_choice"] for s in routes[:half]]
    last = [s["route_choice"] for s in routes[half:]]
    return {
        "scenario": scenario,
        "seed": seed,
        "attempts": attempts,
        "first_half_server_b_share": round(first.count("server_b") / len(first) * 100, 2)
        if first else None,
        "second_half_server_b_share": round(last.count("server_b") / len(last) * 100, 2)
        if last else None,
        "reached_database_pct": round(
            sum(s["reached_database"] for s in result.summaries) / attempts * 100, 2),
    }


def summarize(results):
    """Mean and standard deviation of success over training seeds, per fold and policy."""
    import statistics

    rows = []
    for held in TRAINING_NAMES:
        for policy in POLICY_NAMES:
            matched = [r for r in results if r["held_out"] == held and r["policy"] == policy]
            if not matched:
                continue
            values = [float(r["success_rate"]) for r in matched]
            rows.append({
                "held_out": held,
                "policy": policy,
                "route_invariant": matched[0]["route_invariant"],
                "n_seeds": len(values),
                "success_mean": round(statistics.mean(values), 4),
                "success_sd": round(statistics.stdev(values), 4) if len(values) > 1 else 0.0,
                "per_seed": "|".join(f"{v:.2f}" for v in values),
            })
    return rows


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--seeds", type=int, nargs="+", default=DEFAULT_SEEDS)
    parser.add_argument("--train-episodes", type=int, default=1000)
    parser.add_argument("--eval-episodes", type=int, default=1000)
    parser.add_argument("--output-dir", default=DEFAULT_OUTPUT)
    args = parser.parse_args(argv)

    results, paired = run_loso(args.seeds, args.output_dir, args.train_episodes,
                               args.eval_episodes)
    out = Path(args.output_dir)
    _write(out / "results.csv", results)
    _write(out / "paired_differences.csv", paired)
    _write(out / "summary.csv", summarize(results))
    online = [online_adaptation(name, seed) for name in TRAINING_NAMES for seed in args.seeds]
    _write(out / "online_adaptation.csv", online)
    print(f"Wrote {len(results)} result rows, {len(paired)} paired rows, {len(online)} online rows to {out}")


if __name__ == "__main__":
    main()
