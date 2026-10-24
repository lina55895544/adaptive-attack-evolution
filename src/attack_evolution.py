
import csv
from pathlib import Path

from src.defense_model import DefenseOutcome
from src.q_learning_agent import QLearningAgent
from src.simulation_environment import SimulationEnvironment


def run_attack_evolution(
    scenario_name="a_strong_b_weak",
    attempts=10,
    seed=42,
    q_table_path="outputs/training_multiscenario/q_table.json",
    output_dir="outputs/attack_evolution",
):
    """Run repeated attempts and learn from route outcomes."""

    if attempts < 1:
        raise ValueError("attempts must be at least 1")

    q_path = Path(q_table_path)
    if not q_path.is_file():
        raise FileNotFoundError(
            f"Q-table not found: {q_path}. Train the agent first."
        )

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    agent = QLearningAgent(seed=seed)
    agent.load(q_path)
    agent.epsilon = 0.0

    actions = ["internal_server", "server_b"]
    decision_key = (scenario_name, "web_server", "RETRY", 2)

    records = []
    previous_outcome = "NONE"

    for attempt in range(1, attempts + 1):
        env = SimulationEnvironment(
            max_steps=10,
            scenario_name=scenario_name,
            seed=seed + attempt,
        )
        state = env.reset()

        route_action = None
        route_outcome = "NONE"
        route_q_before = {}
        total_reward = 0.0
        route_record_index = None

        while state.episode_status == "active":
            available = env.available_actions()
            if not available:
                break

            from_node = state.current_node

            if from_node == "web_server":
                route_q_before = agent.get_q_values(
                    decision_key, available
                )
                action = agent.select_action(
                    decision_key, available, training=False
                )
                route_action = action
            else:
                state_key = (
                    state.scenario_name,
                    state.current_node,
                    state.previous_outcome,
                    state.steps,
                )
                action = agent.select_action(
                    state_key, available, training=False
                )

            state, result = env.step(action)

            if from_node == "web_server":
                route_outcome = result.outcome.value

                if result.outcome == DefenseOutcome.BLOCKED:
                    reward = -10.0
                elif result.outcome == DefenseOutcome.DETECTED:
                    reward = -2.0
                else:
                    reward = 2.0

                total_reward += reward
                step_reward = reward
            else:
                step_reward = 0.0

            records.append({
                "attempt": attempt,
                "step": state.steps,
                "from_node": from_node,
                "to_node": action,
                "outcome": result.outcome.value,
                "detected": result.detected,
                "transition_allowed": result.transition_allowed,
                "reward": step_reward,
                "selected_q_before": (
                    route_q_before.get(action, "")
                    if from_node == "web_server"
                    else ""
                ),
                "episode_status": state.episode_status,
                "scenario": scenario_name,
                "previous_attempt_outcome": previous_outcome,
            })

            if from_node == "web_server":
                route_record_index = len(records) - 1

        # Award the target bonus only if the database was actually reached.
        if state.current_node == "database" and route_record_index is not None:
            target_bonus = 8.0
            total_reward += target_bonus
            records[route_record_index]["reward"] += target_bonus

        # Update Q once, after the complete attempt outcome is known.
        if route_action is not None:
            agent.update(
                decision_key,
                route_action,
                total_reward,
                decision_key,
                actions,
                done=False,
            )

            q_after = agent.get_q_values(decision_key, actions)

            print(
                f"Attempt {attempt}: route={route_action}, "
                f"route_outcome={route_outcome}, "
                f"route_reward={total_reward:.2f}"
            )
            print(f"Q before: {route_q_before}")
            print(f"Q after:  {q_after}")

        print(
            f"Attempt {attempt} finished: "
            f"node={state.current_node}, "
            f"route_outcome={route_outcome}, "
            f"route_reward={total_reward:.2f}"
        )

        previous_outcome = route_outcome

    output_file = output_path / "attempt_log.csv"
    fieldnames = [
        "attempt",
        "step",
        "from_node",
        "to_node",
        "outcome",
        "detected",
        "transition_allowed",
        "reward",
        "selected_q_before",
        "episode_status",
        "scenario",
        "previous_attempt_outcome",
    ]

    with output_file.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    evolved_q_path = output_path / "q_table_evolved.json"
    agent.save(evolved_q_path)

    print(f"Attempt log saved to: {output_file}")
    print(f"Evolved Q-table saved to: {evolved_q_path}")
    print(f"Attempts recorded: {attempts}")

    return records


if __name__ == "__main__":
    run_attack_evolution(attempts=10)
