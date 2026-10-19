# Defense Model

> This is a simulated defense used to evaluate an agent inside an isolated,
> abstract simulation. It is **not** a real detection or protection system and
> does not model any real product.

## Purpose
Decide, for every transition the agent attempts, what the simulated defense
does. The agent only chooses the transition; the defense (called by the
environment) chooses the outcome.

## Outcomes
| Outcome | detected | transition_allowed | Meaning |
|---|---|---|---|
| NOT_DETECTED | False | True | Nothing noticed, the transition succeeds |
| DETECTED | True | True | Noticed and recorded, the transition still succeeds |
| BLOCKED | True | False | Noticed and the transition is stopped |

## Sensors
Each sensor has a `SensorProfile`:
- `detect_prob`: probability that a transition through the sensor is detected.
- `block_prob`: probability that a detected transition is also blocked.

Both values must be between 0 and 1.

## Decision rule
For a transition into a node with sensor `S`:
1. If the node has no sensor, the result is `NOT_DETECTED`.
2. Draw a random number `u1`. If `u1 >= effective_detect_prob(S)`, the result is `NOT_DETECTED`.
3. Otherwise the transition is detected. Draw `u2`. If `u2 < block_prob`, the result is `BLOCKED`, otherwise `DETECTED`.

Two random numbers are drawn on every call so that runs with the same seed stay
aligned. A seed makes the decisions repeatable.

## Optional tightening (`detection_boost`)
After the first detection in an episode, every sensor's detect probability
becomes `min(1, detect_prob + detection_boost)` until `reset()` is called.
This models a defense that reacts to the attack. The default is `0.0` (off).

## Interface for the environment (proposed)
The current environment still receives the defense outcome from the caller. It
needs to be updated, together with the environment owner, to call the defense
itself:

```python
defense = build_defense(scenario_name, seed)   # once per run
defense.reset()                                # at the start of EVERY episode
sensor = graph.nodes[next_node].get("sensor")  # None if the node has no sensor
result = defense.decide(sensor)                # a DefenseResult
```

`DefenseResult` fields: `outcome`, `detected`, `transition_allowed`, `sensor_id`.

## Scenarios
Scenarios live in `src/scenarios.py`. Training and test scenarios are kept
separate so that generalization can be measured: test scenarios use probability
values that are never used in training, plus one tightening scenario.

The probability values are an initial proposal and must be agreed with the
Evaluation owner before any experiment is run.

## Limitations
- Two sensors only; outcomes depend on the target node and sensor, not on
  attack details.
- Probabilities are assumptions, not measured from real systems.
- No false alarms or missed-alert modeling (a possible extension).
- Results describe behavior inside this simulation only.