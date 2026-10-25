"""Single-update calculator for the Q-Learning Lab.

The update itself is computed by ``QLearningAgent.update``. This module only
arranges the inputs, and it also computes the intermediate terms so the page
can show them. The result is checked against the agent's answer.
"""

from src.q_learning_agent import QLearningAgent


def compute_update(current_q, reward, alpha, gamma, next_max, terminal):
    """Return the intermediate terms and the agent's new Q-value.

    ``next_max`` is ignored when ``terminal`` is True, matching the agent rule
    that a terminal move has no future value.
    """
    if not 0 < alpha <= 1:
        raise ValueError("alpha must be in (0, 1]")
    if not 0 <= gamma <= 1:
        raise ValueError("gamma must be in [0, 1]")

    agent = QLearningAgent(
        alpha=alpha, gamma=gamma, epsilon=0.0, epsilon_min=0.0, seed=0,
    )
    state = ("lab", "current", "NONE", 0)
    next_state = ("lab", "next", "NOT_DETECTED", 1)

    agent.q_table[(agent.state_key(state), "move")] = float(current_q)
    if not terminal:
        agent.q_table[(agent.state_key(next_state), "next_move")] = float(next_max)

    updated = agent.update(
        state,
        "move",
        float(reward),
        next_state,
        [] if terminal else ["next_move"],
        done=terminal,
    )

    future = 0.0 if terminal else float(next_max)
    target = float(reward) + float(gamma) * future
    td_error = target - float(current_q)
    hand_computed = float(current_q) + float(alpha) * td_error

    return {
        "future": future,
        "target": target,
        "td_error": td_error,
        "new_q": updated,
        "hand_computed": hand_computed,
        "matches_agent": abs(updated - hand_computed) < 1e-9,
    }


def repeated_updates(current_q, reward, alpha, gamma, next_max, terminal, steps):
    """Apply the same transition ``steps`` times with the agent's update."""
    if steps < 0:
        raise ValueError("steps must be non-negative")

    agent = QLearningAgent(
        alpha=alpha, gamma=gamma, epsilon=0.0, epsilon_min=0.0, seed=0,
    )
    state = ("lab", "current", "NONE", 0)
    next_state = ("lab", "next", "NOT_DETECTED", 1)
    key = (agent.state_key(state), "move")
    agent.q_table[key] = float(current_q)
    if not terminal:
        agent.q_table[(agent.state_key(next_state), "next_move")] = float(next_max)

    values = [float(current_q)]
    for _ in range(steps):
        values.append(
            agent.update(
                state,
                "move",
                float(reward),
                next_state,
                [] if terminal else ["next_move"],
                done=terminal,
            )
        )
    return values
