"""Step-by-step traces of a single simulated episode.

Used by the dashboard's Simulation Explorer and by tests. The function calls
the real environment, defense model, reward function and policy, so the
trace is exactly what the engine produced. It never updates a Q-table.
"""

from src.q_learning_agent import QLearningAgent
from src.rewards import transition_reward
from src.simulation_environment import SimulationEnvironment


def run_traced_episode(policy, scenario_name, seed, max_steps=10):
    """Run one episode and return its per-step trace.

    ``policy`` is either a ``QLearningAgent`` (used greedily, no update) or any
    object with ``select_action(state, actions)``. The result is a dict with
    ``steps`` (one dict per attempted transition), ``final_node``,
    ``terminal_reason``, ``status`` and ``total_reward``.
    """
    if max_steps < 1:
        raise ValueError("max_steps must be at least 1")

    env = SimulationEnvironment(
        max_steps=max_steps,
        scenario_name=scenario_name,
        seed=seed,
    )
    state = env.reset()
    steps = []
    total_reward = 0.0

    while state.episode_status == "active":
        actions = env.available_actions()
        if not actions:
            break

        if isinstance(policy, QLearningAgent):
            q_values = policy.get_q_values(state, actions)
            action = policy.select_action(state, actions, training=False)
            state_key = policy.state_key(state)
        else:
            q_values = {}
            action = policy.select_action(state, actions)
            state_key = None

        from_node = state.current_node
        previous_outcome = state.previous_outcome
        steps_before = state.steps

        state, result = env.step(action)
        event = env.event_log[-1]

        reward = transition_reward(
            result.outcome,
            result.transition_allowed,
            event["to_node"],
        )
        total_reward += reward

        steps.append({
            "step": state.steps,
            "from_node": from_node,
            "to_node": event["to_node"],
            "available_actions": actions,
            "q_values": q_values,
            "selected_action": action,
            "state_previous_outcome": previous_outcome,
            "state_steps": steps_before,
            "state_key": state_key,
            "sensor_id": result.sensor_id,
            "outcome": result.outcome.value,
            "detected": result.detected,
            "transition_allowed": result.transition_allowed,
            "reward": reward,
            "episode_status": state.episode_status,
            "terminal_reason": state.terminal_reason,
            "current_node_after": state.current_node,
            "decision_count": state.decision_count,
            "progress_steps": state.progress_steps,
            "defense_mode": state.defense_mode,
        })

    return {
        "scenario": scenario_name,
        "seed": seed,
        "steps": steps,
        "final_node": state.current_node,
        "status": state.episode_status,
        "terminal_reason": state.terminal_reason,
        "total_reward": total_reward,
    }
