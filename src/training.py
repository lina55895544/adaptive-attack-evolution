
import argparse
import csv
import json
from pathlib import Path

from src.q_learning_agent import QLearningAgent
from src.rewards import transition_reward
from src.scenarios import TRAIN_SCENARIOS
from src.simulation_environment import SimulationEnvironment
from src.network_model import TOPOLOGY_V1, TOPOLOGY_V3_FAMILY, topology_fingerprint
from src.provenance import write_q_metadata


EPISODE_FIELDS = [
    "episode",
    "steps",
    "total_reward",
    "final_node",
    "status",
    "terminal_reason",
    "epsilon",
    "scenario",
    "decision_count",
    "progress_steps",
    "blocked_transitions",
]


def train_agent(
    episodes=100,
    max_steps=10,
    seed=42,
    output_dir="outputs",
    scenario_name="all",
    scenario_aware=True,
    scenarios=None,
    topology_id=TOPOLOGY_V1,
    max_decisions=None,
    sensor_c_enabled=False,
    sensor_c_detect_prob=0.5,
    sensor_c_block_prob=0.2,
    feedback_mode="full",
    progress_callback=None,
):
    """Train a Q-learning agent over the training scenarios.

    Episodes cycle through the selected training scenarios in order. Each
    episode gets its own environment seeded with ``seed + episode``, while
    the agent's Q-table persists across all episodes.

    With ``scenario_aware=False`` the scenario is removed from the state key,
    so all training scenarios share one set of Q-values.
    """
    if episodes < 1:
        raise ValueError("episodes must be at least 1")

    decision_cap = max_decisions if max_decisions is not None else max_steps
    if decision_cap < 1:
        raise ValueError("max_decisions must be at least 1")

    if scenarios is not None:
        # Explicit list (for example, a leave-one-out fold). Only training
        # scenario names are accepted, so held-out test scenarios cannot enter.
        scenarios = list(scenarios)
        if not scenarios:
            raise ValueError("scenarios must not be empty")
        unknown = [name for name in scenarios if name not in TRAIN_SCENARIOS]
        if unknown:
            raise ValueError(
                f"Not training scenarios: {unknown}. Choose from {list(TRAIN_SCENARIOS)}"
            )

    if scenarios is None and scenario_name != "all" and scenario_name not in TRAIN_SCENARIOS:
        raise ValueError(
            f"Unknown training scenario: {scenario_name}. "
            f"Choose 'all' or one of {list(TRAIN_SCENARIOS)}"
        )

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    agent = QLearningAgent(seed=seed, scenario_aware=scenario_aware,
                           feedback_mode=feedback_mode,
                           collapse_defense_state=(topology_id in TOPOLOGY_V3_FAMILY))

    if scenarios is not None:
        training_scenarios = scenarios
    elif scenario_name == "all":
        training_scenarios = list(TRAIN_SCENARIOS.keys())
    else:
        training_scenarios = [scenario_name]

    episode_results = []
    event_records = []
    unified_events = []
    event_index = 0

    def add_event(event):
        nonlocal event_index
        phase_order = {
            "attempt_start": 0, "decision_made": 1,
            "defense_responded": 2, "q_updated": 3,
            "q_update_skipped": 3, "attempt_end": 4,
        }.get(event.get("event_type"), 0)
        event.update({
            "event_index": event_index,
            "sequence_number": event_index,
            "event_id": f"train-{seed}:{event_index}",
            "schema_version": 2,
            "event_schema_version": 2,
            "simulation_timestamp": event_index,
            "elapsed_simulation_time": event_index,
            "simulation_tick": event_index,
            "phase_order": phase_order,
            "event_phase": {
                "attempt_start": "attempt_started",
                "decision": "decision_made",
                "attempt_end": "attempt_ended",
            }.get(event["event_type"], event["event_type"]),
            "experiment_version": topology_id,
        })
        event_index += 1
        unified_events.append(event)

    for episode in range(1, episodes + 1):
        episode_scenario = training_scenarios[
            (episode - 1) % len(training_scenarios)
        ]

        environment = SimulationEnvironment(
            max_decisions=decision_cap,
            scenario_name=episode_scenario,
            seed=seed + episode,
            topology_id=topology_id,
            sensor_c_enabled=sensor_c_enabled,
            sensor_c_detect_prob=sensor_c_detect_prob,
            sensor_c_block_prob=sensor_c_block_prob,
        )

        state = environment.reset()
        total_reward = 0.0
        attempt_id = f"train-{seed}:episode:{episode}"
        add_event({
            "event_type": "attempt_start", "run_id": f"train-{seed}",
            "attempt_id": attempt_id, "attempt": episode,
            "scenario": episode_scenario, "topology_id": topology_id,
            "node": state.current_node, "seed": seed + episode,
        })

        while state.episode_status == "active":
            actions = environment.available_actions()

            if not actions:
                break

            # Key the decision BEFORE stepping. The environment mutates its
            # state object, so the key is built from a snapshot.
            old_key = agent.state_key(state)
            q_before = agent.get_q_values(old_key, actions)
            from_node = state.current_node
            state_before = {
                "scenario": episode_scenario, "node": from_node,
                "defense_mode": state.defense_mode,
                "progress_steps": state.progress_steps,
            }
            decision_id = f"{attempt_id}:decision:{state.decision_count + 1}"

            action = agent.select_action(
                old_key,
                actions,
                training=True,
            )

            selection = dict(agent.last_selection)
            decision_event = {
                "event_type": "decision_made", "run_id": f"train-{seed}",
                "attempt": episode, "attempt_id": attempt_id,
                "decision_id": decision_id, "scenario": episode_scenario,
                "topology_id": topology_id, "step": state.decision_count + 1,
                "from_node": from_node, "to_node": action,
                "attempted_node": action,
                "available_actions": list(actions), "q_values_before": q_before,
                "selected_q_before": q_before[action], "epsilon": agent.epsilon,
                "selection_reason": selection.get("reason", "unknown"),
                "is_exploration": selection.get("reason") == "epsilon_exploration",
                "state": {
                    "scenario": episode_scenario, "node": old_key[1],
                    "defense_mode": old_key[2], "progress_steps": old_key[3],
                },
                "q_state": {
                    "scenario": episode_scenario, "node": old_key[1],
                    "defense_mode": old_key[2], "progress_steps": old_key[3],
                },
                "simulation_state": state_before,
            }
            add_event(decision_event)

            sensor_id = environment.graph.nodes[action].get("sensor")
            effective_detection_probability = (
                environment.defense.effective_detect_prob(sensor_id)
                if sensor_id else 0.0
            )
            effective_blocking_probability = (
                environment.defense.effective_block_prob(sensor_id) if sensor_id else 0.0
            )
            defense_mode_before = state.defense_mode

            state, result = environment.step(action)
            event = environment.event_log[-1]

            reward = transition_reward(
                result.outcome,
                result.transition_allowed,
                event["to_node"],
                feedback_mode=feedback_mode,
            )

            new_key = agent.state_key(state)
            done = state.terminal_reason in ("reached_database", "dead_end")
            next_actions = [] if done else list(environment.graph.successors(state.current_node))
            future_q = (max(agent.q_table.get((new_key, next_action), 0.0)
                            for next_action in next_actions) if next_actions else 0.0)
            target = reward + agent.gamma * future_q

            agent.update(
                old_key,
                action,
                reward,
                new_key,
                next_actions,
                done,
            )
            q_after = agent.q_table[(old_key, action)]

            reward_parts = {
                "defense_outcome": reward - (10.0 if result.transition_allowed and action == "database" else 0.0),
                "target_reached_bonus": 10.0 if result.transition_allowed and action == "database" else 0.0,
            }
            add_event({
                "event_type": "defense_responded", "run_id": f"train-{seed}",
                "attempt": episode, "attempt_id": attempt_id,
                "decision_id": decision_id, "scenario": episode_scenario,
                "topology_id": topology_id, "from_node": from_node,
                "requested_node": action, "attempted_node": action,
                "sensor_id": result.sensor_id,
                "effective_detection_probability": effective_detection_probability,
                "effective_blocking_probability": effective_blocking_probability,
                "sensor_enabled": bool(sensor_id and sensor_id not in environment.defense.disabled_sensors),
                "outcome": result.outcome.value, "detected": result.detected,
                "transition_allowed": result.transition_allowed,
                "entered_node": action if result.transition_allowed else None,
                "current_node_after": state.current_node,
                "defense_mode_before": defense_mode_before,
                "defense_mode_after": state.defense_mode,
                "progress_steps": state.progress_steps,
                "decision_count": state.decision_count,
                "reward": reward, "reward_components": reward_parts,
                "episode_status": state.episode_status,
                "terminal_reason": state.terminal_reason,
            })
            add_event({
                "event_type": "q_updated", "run_id": f"train-{seed}",
                "attempt": episode, "attempt_id": attempt_id,
                "decision_id": decision_id, "scenario": episode_scenario,
                "topology_id": topology_id,
                "state": state_before,
                "action": action,
                "state_after": {
                    "scenario": episode_scenario, "node": state.current_node,
                    "defense_mode": state.defense_mode,
                    "progress_steps": state.progress_steps,
                },
                "q_state_after": {
                    "scenario": episode_scenario, "node": new_key[1],
                    "defense_mode": new_key[2], "progress_steps": new_key[3],
                },
                "simulation_state_after": {
                    "scenario": episode_scenario, "node": state.current_node,
                    "defense_mode": state.defense_mode,
                    "progress_steps": state.progress_steps,
                },
                "q_before": q_before[action], "selected_q_before": q_before[action],
                "q_after": q_after, "reward": reward,
                "alpha": agent.alpha, "gamma": agent.gamma,
                "future_q": future_q, "target": target,
                "td_error": target - q_before[action],
                "future_actions": list(next_actions),
                "terminal_update": done,
                "learning_update": True,
            })

            total_reward += reward

            event_records.append({
                "episode": episode,
                "step": state.steps,
                "from_node": event["from_node"],
                "to_node": event["to_node"],
                "outcome": result.outcome.value,
                "detected": result.detected,
                "transition_allowed": result.transition_allowed,
                "sensor_id": result.sensor_id,
                "reward": reward,
                "episode_status": state.episode_status,
                "terminal_reason": state.terminal_reason,
                "scenario": episode_scenario,
                "decision_count": state.decision_count,
                "progress_steps": state.progress_steps,
                "defense_mode": state.defense_mode,
                "topology_id": topology_id,
            })

        agent.decay_epsilon()

        episode_results.append({
            "episode": episode,
            "steps": state.steps,
            "total_reward": total_reward,
            "final_node": state.current_node,
            "status": state.episode_status,
            "terminal_reason": state.terminal_reason,
            "epsilon": agent.epsilon,
            "scenario": episode_scenario,
            "decision_count": state.decision_count,
            "progress_steps": state.progress_steps,
            "blocked_transitions": sum(1 for e in environment.event_log
                                        if e["outcome"] == "BLOCKED"),
        })
        if progress_callback is not None:
            progress_callback(episode, episodes, dict(episode_results[-1]))
        add_event({
            "event_type": "attempt_end", "run_id": f"train-{seed}",
            "attempt": episode, "attempt_id": attempt_id,
            "scenario": episode_scenario, "topology_id": topology_id,
            "final_node": state.current_node,
            "terminal_reason": state.terminal_reason,
            "steps": state.decision_count,
            "decision_count": state.decision_count,
            "progress_steps": state.progress_steps,
            "blocked_transitions": sum(1 for e in environment.event_log
                                        if e["outcome"] == "BLOCKED"),
            "total_reward": total_reward,
            "reached_database": state.current_node == "database",
        })

    with (output_path / "training_results.csv").open(
        "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(file, fieldnames=EPISODE_FIELDS)
        writer.writeheader()
        writer.writerows(episode_results)

    with (output_path / "event_log.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(event_records, file, indent=2, ensure_ascii=False)

    with (output_path / "events.json").open("w", encoding="utf-8") as file:
        json.dump(unified_events, file, indent=2, ensure_ascii=False)

    agent.save(output_path / "q_table.json")
    write_q_metadata(
        output_path / "q_table.json", topology_id=topology_id,
        sensor_c_enabled=bool(sensor_c_enabled and topology_id in TOPOLOGY_V3_FAMILY),
        sensor_c_detect_prob=sensor_c_detect_prob,
        sensor_c_block_prob=sensor_c_block_prob,
        feedback_mode=feedback_mode,
    )

    run_config = {
        "episodes": episodes,
        "max_steps": max_steps,
        "max_decisions": decision_cap,
        "topology_id": topology_id,
        "experiment_version": topology_id,
        "topology_fingerprint": topology_fingerprint(topology_id),
        "sensor_c_enabled": bool(sensor_c_enabled and topology_id in TOPOLOGY_V3_FAMILY),
        "sensor_c_detect_prob": sensor_c_detect_prob if sensor_c_enabled else None,
        "sensor_c_block_prob": sensor_c_block_prob if sensor_c_enabled else None,
        "feedback_mode": feedback_mode,
        "q_state_defense_mode": "collapsed" if topology_id in TOPOLOGY_V3_FAMILY else "observed",
        "event_schema_version": 2,
        "state_schema_version": 2,
        "seed": seed,
        "scenario_name": scenario_name,
        "training_scenarios": training_scenarios,
        "scenario_aware": scenario_aware,
        "alpha": agent.alpha,
        "gamma": agent.gamma,
        "q_table_entries": len(agent.q_table),
    }

    with (output_path / "run_config.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(run_config, file, indent=2)

    return agent, episode_results


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Train the Q-learning agent on the training scenarios."
    )
    parser.add_argument("--episodes", type=int, default=1000)
    parser.add_argument("--max-steps", "--max-decisions", dest="max_steps", type=int, default=10)
    parser.add_argument("--topology", choices=["aae_v1", "aae_v2", "aae_v3", "aae_v3_r2"], default=TOPOLOGY_V1)
    parser.add_argument("--sensor-c", action="store_true")
    parser.add_argument("--sensor-c-detect-prob", type=float, default=0.5)
    parser.add_argument("--sensor-c-block-prob", type=float, default=0.2)
    parser.add_argument("--feedback-mode", choices=["full", "feedback_ablation"], default="full")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument(
        "--scenario",
        default="all",
        help="'all' or one training scenario name",
    )
    parser.add_argument(
        "--output-dir",
        default="outputs/training_multiscenario",
    )
    parser.add_argument(
        "--scenario-agnostic",
        action="store_true",
        help="Share Q-values across scenarios (scenario removed from state)",
    )
    args = parser.parse_args(argv)

    agent, results = train_agent(
        episodes=args.episodes,
        max_steps=args.max_steps,
        seed=args.seed,
        output_dir=args.output_dir,
        scenario_name=args.scenario,
        scenario_aware=not args.scenario_agnostic,
        topology_id=args.topology,
        sensor_c_enabled=args.sensor_c,
        sensor_c_detect_prob=args.sensor_c_detect_prob,
        sensor_c_block_prob=args.sensor_c_block_prob,
        feedback_mode=args.feedback_mode,
    )

    print("Training completed.")
    print(f"Episodes: {len(results)}")
    print(f"Final epsilon: {agent.epsilon:.4f}")
    print("Scenarios used:", sorted({r["scenario"] for r in results}))
    print(f"Results saved in {args.output_dir}")


if __name__ == "__main__":
    main()
