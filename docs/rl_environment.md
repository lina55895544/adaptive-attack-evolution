# Reinforcement Learning Environment

## Purpose

Define the reinforcement learning environment for the Adaptive Attack Evolution
simulation. The environment is a finite, abstract graph. No real systems are
contacted or modified.

## Graph

Six nodes and six directed edges (`src/network_model.py`):

`attacker -> internet -> web_server -> {internal_server, server_b} -> database`

`internal_server` is guarded by Sensor A. `server_b` is guarded by Sensor B.
`database` is the target. Transitions into nodes without a sensor always
return `NOT_DETECTED`.

## State

`SimulationState` (`src/simulation_environment.py`) holds:

- `current_node`: where the attempt is.
- `previous_outcome`: outcome of the last attempted transition (`NONE` at start).
- `episode_status`: `active` or `terminated`.
- `steps`: number of attempted transitions.
- `scenario_name`: the defense scenario in use.
- `terminal_reason`: why the attempt ended (see Termination).

The learning state key is derived from these fields; see
[q_learning_agent.md](q_learning_agent.md#state-key).

## Actions

An action is an outgoing edge of the current node. Only the graph's successors
are allowed; any other target raises `ValueError`.

## Defense Outcomes and Transitions

Implemented in `src/defense_model.py` and `SimulationEnvironment.step`.

| Outcome | Transition allowed | Attempt continues | Notes |
| --- | --- | --- | --- |
| `NOT_DETECTED` | yes | yes | |
| `DETECTED` | yes | yes | The defense saw the transition but did not stop it. |
| `BLOCKED` | **no** | **no** | The current node is unchanged. The destination is never entered. |

`DETECTED` is not treated as blocking. Only `BLOCKED` ends an attempt through
the defense.

## Termination

An attempt ends with one of these `terminal_reason` values:

- `blocked`: the transition was BLOCKED. `current_node` stays at the origin.
- `reached_database`: an allowed transition entered `database`.
- `dead_end`: the new node has no successors.
- `max_steps`: the step limit was reached.

A new attempt starts with `SimulationEnvironment.reset()` or a new environment.
Resetting clears the event log, `terminal_reason` and defense boost, but not the
learned Q-table (which lives in the agent). The defense RNG is not reseeded by
`reset()`. Create a new environment with a new seed for each independent attempt.

## Reward

Defined once in `src/rewards.py` and used by training, evaluation and attack
evolution:

| Event | Reward |
| --- | --- |
| BLOCKED | -5.0 |
| DETECTED | -1.0 |
| NOT_DETECTED | +1.0 |
| Allowed transition into `database` (added to the above) | +10.0 |

A blocked transition never reaches `database`, so it never receives the bonus.
Each attempted transition is rewarded exactly once.

Earlier attack evolution used different values (-10, -2, +2, plus an +8 bonus
on the attempt total). Those values have been replaced by the shared function
so that the learned values keep one meaning.

## Episode Totals

`total_reward` in training and evaluation is the sum of the per-transition
rewards in one attempt. `average_steps` counts attempted transitions.

## Learning Algorithm

Tabular Q-learning. See [q_learning_agent.md](q_learning_agent.md).

## Evaluation

Held-out scenarios: `a_very_strong`, `b_very_strong`, `weak_both`, `tightening`
(`src/scenarios.py`). Metrics are defined in `src/metrics.py`.
See the README for commands and output locations.

## Safety

All actions and outcomes exist only within the abstract simulation environment.
