

# Q-Learning Agent

## Purpose

The Q-learning agent selects actions within the abstract simulation environment and learns action values from simulated rewards.

## Implementation

The agent is implemented in `src/q_learning_agent.py` as the `QLearningAgent` class.

## Q-Table

The Q-table stores an estimated value for each state-action pair. Unseen state-action pairs default to a value of `0.0`.

## Action Selection

The agent uses an epsilon-greedy strategy during training:

- With probability `epsilon`, it selects a random available action.
- Otherwise, it selects an action with the highest estimated Q-value among the available actions.
- Random selection breaks ties between actions with equal Q-values.
- The agent raises a `ValueError` if the available action list is empty.

When `training=False`, epsilon-based exploration is disabled.

## Q-Value Update

The agent updates its Q-value using the Q-learning rule:

`Q(s,a) = Q(s,a) + alpha * (target - Q(s,a))`

For non-terminal transitions with available next actions:

`target = reward + gamma * max Q(next_state, next_action)`

For terminal transitions, or when no next actions are available:

`target = reward`

## Hyperparameters

- `alpha`: learning rate.
- `gamma`: discount factor.
- `epsilon`: exploration probability during training.
- `epsilon_min`: minimum exploration probability.
- `epsilon_decay`: factor used to reduce epsilon.
- `seed`: initializes the agent's random number generator.

## Exploration Decay

The `decay_epsilon()` method reduces epsilon according to `epsilon_decay`, without allowing it to fall below `epsilon_min`.

## Saving and Loading

The `save(path)` method stores Q-table entries in JSON format.

The `load(path)` method restores the Q-table from a JSON file.

## Q-Value Inspection

The `get_q_values(state, available_actions)` method returns the current Q-values for the supplied available actions. Unseen state-action pairs return `0.0`.

## Testing

Tests are located in `tests/test_q_learning_agent.py`.

The current test run passed five tests covering action validity, epsilon decay, Q-value updates, saving and loading, and terminal-state updates.

## Integration Notes

The environment and training components must agree on the state representation, available-action format, reward values, and episode termination behavior.

The environment's reward function and evaluation metrics are not finalized in the current environment documentation.