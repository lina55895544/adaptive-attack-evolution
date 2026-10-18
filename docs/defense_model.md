# Defense Model

## Purpose
Define the simulated defense outcomes used in the prototype.

## Initial Outcomes
- `DETECTED`: the simulated event was detected.
- `BLOCKED`: the simulated transition was denied.
- `NOT_DETECTED`: no detection was recorded for the event.

## Event Information
Each event may record:
- Whether detection occurred.
- Whether the simulated transition was allowed.
- The sensor that reported the event, if applicable.
- Whether the simulation episode remains active.

## Feedback Requirement
The defense outcome must be passed to the agent before its next decision.

## Safety
All outcomes are generated inside the simulation. No real systems are contacted or modified.

## Evaluation
The agent's decisions and defense outcomes will be recorded and evaluated through repeatable experiments.