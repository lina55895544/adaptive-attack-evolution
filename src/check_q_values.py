"""Print the learned Q-values at the route decision for each training scenario.

Usage: python -m src.check_q_values [--q-table PATH]
"""

import argparse

from src.q_learning_agent import QLearningAgent
from src.simulation_environment import SimulationEnvironment


DEFAULT_Q_TABLE = "outputs/training_multiscenario/q_table.json"
SCENARIOS = ["a_strong_b_weak", "b_strong_a_weak", "balanced"]


def check_route_values(q_table_path=DEFAULT_Q_TABLE, scenarios=SCENARIOS):
    """Return {scenario: (q_values, selected_action)} at web_server."""
    agent = QLearningAgent(seed=42)
    agent.load(q_table_path)

    results = {}
    for scenario in scenarios:
        env = SimulationEnvironment(scenario_name=scenario, seed=42)
        state = env.reset()

        while state.current_node != "web_server" and state.episode_status == "active":
            actions = env.available_actions()
            if not actions:
                break
            state, _ = env.step(actions[0])

        if state.current_node != "web_server":
            results[scenario] = None
            continue

        actions = env.available_actions()
        q_values = agent.get_q_values(state, actions)
        action = agent.select_action(state, actions, training=False)
        results[scenario] = (q_values, action)

    return results


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--q-table", default=DEFAULT_Q_TABLE)
    args = parser.parse_args(argv)

    for scenario, outcome in check_route_values(args.q_table).items():
        print(f"\nScenario: {scenario}")
        if outcome is None:
            print("Could not reach web_server.")
            continue
        q_values, action = outcome
        print("Q-values:", q_values)
        print("Selected action:", action)


if __name__ == "__main__":
    main()
