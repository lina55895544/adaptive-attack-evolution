
# Reinforcement Learning Environment

## Purpose

Define the reinforcement learning environment for the
Adaptive Attack Evolution simulation.

## Environment

The environment is a finite, abstract graph simulation.
No real systems are contacted or modified.

## State

The state represents the current simulation node,
the previous simulated defense outcome, and the episode status.

## Actions

The agent can select only from the explicitly defined
abstract transitions available in the current state.

## Observations

After each simulated transition, the environment returns
the resulting state and the simulated defense outcome.

## Reward

The reward function must be defined before training.
Rewards must reflect the research objective and must not
be chosen merely to produce favorable results.

## Episode Termination

An episode ends when a configured terminal condition is reached,
no valid actions remain, or the maximum step limit is reached.

## Learning Algorithm

Q-learning is the planned initial algorithm.

## Evaluation

The learned policy will be compared with a fixed-policy
baseline across repeatable simulation episodes.

Metrics and reward values must be specified before experiments.

## Safety

All actions and outcomes exist only within the abstract
simulation environment.



## Initial State and Action Design

### State Representation

The initial state includes:

- Current node in the abstract graph.
- Previous defense outcome.
- Whether the episode is active or terminated.

### Action Representation

An action represents selecting one valid outgoing edge
from the current node in the abstract graph.

The agent cannot select an edge that does not exist.

### Defense Feedback

After an action is selected, the environment records
the simulated defense outcome and updates the state.

### Reward Design

Reward values are not finalized yet.

The reward function must be defined according to the
research objective before training begins.

### Initial Constraints

- The simulation uses the existing six-node graph.
- All actions remain inside the abstract environment.
- Episodes have a finite maximum step count.
- Agent decisions and defense outcomes must be recorded.

### Open Questions

- Should the previous defense outcome be part of the state?
- How should a blocked transition affect the next state?
- What terminal conditions should be used?
- Which evaluation metrics will be reported?
