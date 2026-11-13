# Defense Model

## Purpose

Define the simulated defense outcomes used by `src/defense_model.py`. All outcomes are generated inside the simulation.

## Outcomes

| Outcome | Transition allowed | Attempt continues | Meaning |
|---|---|---|---|
| `NOT_DETECTED` | yes | yes | No sensor detected the transition. |
| `DETECTED` | yes | yes | A sensor detected the transition but did not stop it. |
| `BLOCKED` | no | yes, unless a terminal condition applies | A sensor detected the transition and the control stopped it. The current node and successful-movement count do not change; the decision count does. |

`BLOCKED` rejects that transition but does not itself end the attempt. The agent can
choose another outgoing edge from the same node. The configured decision cap can end
the attempt after a blocked decision. `DETECTED` allows the transition and does not
end the attempt.

## Decision rule

Each guarded transition uses two draws from the defense's seeded generator:

1. `detect_roll < P(detected)`? If not, the outcome is `NOT_DETECTED`.
2. Otherwise, `block_roll < P(blocked | detected)`? If yes, the outcome is `BLOCKED`; if not, `DETECTED`.

So `P(blocked) = P(detected) · P(blocked | detected)` for a guarded transition.

Transitions into nodes without a sensor always return `NOT_DETECTED`, and their two draws are still consumed so that the random sequence stays aligned across scenarios.

## Detection boost

A scenario may set `detection_boost`. After the first detection in an attempt, `P(detected)` increases by the boost, capped at 1. `reset()` clears the boost; a new environment starts without it. The `tightening` held-out scenario uses a boost of 0.3.

## Scenarios

`src/scenarios.py` defines seven scenarios, three for training and four held out. Values are listed on the Network & Defense page. The module describes them as an initial proposal to be confirmed before experiments.

## Feedback requirement

The defense outcome is written to the environment's event log and to the state's `previous_outcome` before the next decision. The next state key therefore contains it.

## Safety

All outcomes are generated inside the simulation. No real systems are contacted or modified.
