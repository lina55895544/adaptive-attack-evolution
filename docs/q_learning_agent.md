# Q-Learning Agent

## Purpose

The Q-learning agent chooses routes inside the abstract simulation and learns
action values from simulated rewards.

## Implementation

`src/q_learning_agent.py`, class `QLearningAgent`.

## State Key

Every caller converts simulation states with `QLearningAgent.state_key`:

`(scenario, node, previous_outcome, steps)`

- `scenario`: the scenario name. With `scenario_aware=False` it is replaced by
  `ANY_SCENARIO` (`"*"`), so all scenarios share one set of values.
- `node`: the current node.
- `previous_outcome`: outcome of the transition that entered the node
  (`NONE` at the start).
- `steps`: number of attempted transitions so far.

The route decision at `web_server` therefore has the key
`(scenario, "web_server", "NOT_DETECTED", 2)`. The transition into
`web_server` has no sensor, so its outcome is always `NOT_DETECTED`.

Training, evaluation and attack evolution all produce this key from the same
simulation state. Tuples of length 4 are accepted in place of states; any
other length raises `ValueError`.

## Q-Table

A dictionary `(state_key, action) -> value`. Unseen pairs return `0.0`.

## Action Selection

- `training=True`: epsilon-greedy.
- `training=False`: greedy. Ties are broken uniformly with the agent's RNG.
- An empty action list raises `ValueError`.

## Q-Value Update

`Q(s,a) = Q(s,a) + alpha * (target - Q(s,a))`

- Non-terminal transition with next actions:
  `target = reward + gamma * max_a' Q(s', a')`
- Terminal transition (`done=True`), or no next actions:
  `target = reward`

The update applies to the state-action pair that was actually taken. Each
transition is updated once, immediately after it is executed. `update` is the
only method that changes values. `get_q_values` and `select_action` with
`training=False` never change the table.

## Blocked Transitions

A `BLOCKED` transition ends the attempt. Its update therefore uses
`target = reward` (no future value). Example with alpha 0.1 and a route value of
9.0: `9.0 + 0.1 * (-5.0 - 9.0) = 7.6`.

## Hyperparameters

- `alpha` (default 0.1): learning rate.
- `gamma` (default 0.95): discount factor.
- `epsilon`, `epsilon_min`, `epsilon_decay`: exploration schedule used during training.
- `seed`: seeds the agent's RNG.
- `scenario_aware` (default True): see State Key.

## Saving and Loading

`save(path)` writes a JSON list of `{"state", "action", "value"}` entries,
sorted by key for deterministic output. `load(path)` restores the table.

## Compatibility

Q-tables written before the scenario field was added (`["web_server", "NONE", 10]`
style states, for example `outputs/q_table.json` and `outputs/training_1000/`)
are rejected by `load` with a `ValueError`. They cannot be mapped to the current
state key because the scenario they were trained on is not recorded. Retrain to
produce a compatible table.

`outputs/training_multiscenario/q_table.json` is compatible. Retraining it with
the current code (seed 42, 1000 episodes) reproduces it exactly.

## Attack Evolution and the Old RETRY State

Earlier attack evolution decided with the key `(scenario, "web_server", "RETRY", 2)`.
Training never produces a `RETRY` state, so those values were always 0.0 and the
first decision was a random tie-break. That key has been removed. Attack
evolution now uses the same key as training. Feedback from earlier attempts
reaches later decisions only through the updated Q-values of that same key.

## Testing

Tests are in `tests/test_q_learning_agent.py`, `tests/test_feedback_loop.py`,
`tests/test_closed_loop.py` and `tests/test_attack_evolution.py`.
