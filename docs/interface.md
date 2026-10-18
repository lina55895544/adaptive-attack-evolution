# Simulation Interface Documentation

## 1. Overview

The simulation environment provides an abstract, isolated network for the Adaptive Attack Evolution project. It connects the network model, simulated defense outcomes, and the Q-learning agent through a common interface.

The simulation does not interact with real systems.

## 2. Network Model

The network is represented as a directed graph created by `build_network()` in `src/network_model.py`.

The network contains six nodes:

- `attacker`
- `internet`
- `web_server`
- `internal_server`
- `server_b`
- `database`

The directed edges are:

- `attacker -> internet`
- `internet -> web_server`
- `web_server -> internal_server`
- `web_server -> server_b`
- `internal_server -> database`
- `server_b -> database`

The graph defines the permitted transitions between nodes.

## 3. Simulation State

`SimulationState` represents the current state of an episode.

It contains:

| Field | Description |
|---|---|
| `current_node` | The current node in the simulation |
| `previous_outcome` | The most recent simulated defense outcome |
| `episode_status` | Whether the episode is active or terminated |
| `steps` | Number of simulation steps completed |

## 4. SimulationEnvironment API

The environment is implemented in `src/simulation_environment.py`.

### `SimulationEnvironment(max_steps=10)`

Creates the simulation environment.

`max_steps` specifies the maximum number of steps in an episode and must be at least 1.

### `reset()`

Resets the event log and initializes the episode at the `attacker` node.

Returns the initial `SimulationState`.

### `available_actions()`

Returns the nodes reachable from the current node when the episode is active.

Raises `RuntimeError` if called before `reset()`.

Returns an empty list when the episode has terminated.

### `step(next_node, outcome, sensor_id=None)`

Executes one simulated transition.

Parameters:

- `next_node`: The destination node, which must be an available action.
- `outcome`: A valid `DefenseOutcome` value.
- `sensor_id`: Optional sensor identifier.

The environment evaluates the defense outcome using `evaluate_event()`, updates the state, and appends an event to `event_log`.

Returns a tuple containing:

1. The updated `SimulationState`.
2. The defense evaluation result.

The environment raises an error if the episode has not been initialized, has already terminated, the destination is not available, or the outcome is invalid.

## 5. Defense Interface

The environment imports `DefenseOutcome` and `evaluate_event` from `src/defense_model.py`.

The defense evaluation result provides information such as the outcome, whether the event was detected, whether the transition was allowed, and the sensor identifier.

The exact outcome values and defense behavior are defined by the defense module.

## 6. Q-Learning Agent Integration

The Q-learning agent can use the state fields to