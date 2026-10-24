
from src.q_learning_agent import QLearningAgent
from src.simulation_environment import SimulationEnvironment

agent = QLearningAgent(seed=42)
agent.load("outputs/training_multiscenario/q_table.json")

scenarios = [
    "a_strong_b_weak",
    "b_strong_a_weak",
    "balanced",
]

for scenario in scenarios:
    env = SimulationEnvironment(
        scenario_name=scenario,
        seed=42,
    )
    state = env.reset()

    while state.current_node != "web_server" and state.episode_status == "active":
        actions = env.available_actions()
        if not actions:
            break
        state, _ = env.step(actions[0])

    print(f"\nScenario: {scenario}")

    if state.current_node == "web_server":
        state_key = (
            scenario,
            state.current_node,
            state.previous_outcome,
            state.steps,
        )
        actions = env.available_actions()

        q_values = agent.get_q_values(state_key, actions)
        action = agent.select_action(
            state_key,
            actions,
            training=False,
        )

        print("Q-values:", q_values)
        print("Selected action:", action)
    else:
        print("Could not reach web_server.")
