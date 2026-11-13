# `src/defense_model.py`

[Open source file](../../src/defense_model.py)

## Declared purpose

No docstring is declared for this symbol. See its source for the complete implementation.

## Imports and dependencies

- `dataclasses`
- `enum`
- `random`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

### `class DefenseOutcome` (line 6)

No docstring is declared for this symbol. See its source for the complete implementation.

No methods declared.
### `class DefenseResult` (line 13)

No docstring is declared for this symbol. See its source for the complete implementation.

No methods declared.
### `class SensorProfile` (line 55)

Probabilistic behavior of one simulated sensor.

- **`__post_init__self`** (line 61): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees. Contains explicit raise statements; see source for exception types and conditions.
### `class DefenseModel` (line 70)

Decides the defense outcome of a transition.

- **`__init__self, sensors, seed=None, detection_boost=0.0, disabled_sensors=()`** (line 73): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees. Contains explicit raise statements; see source for exception types and conditions.
- **`resetself, seed=None`** (line 83): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`effective_detect_probself, sensor_id`** (line 89): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`effective_block_probself, sensor_id`** (line 99): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`decideself, sensor_id=None`** (line 104): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees. Contains explicit raise statements; see source for exception types and conditions.

## Top-level functions

### `evaluate_eventoutcome: DefenseOutcome, sensor_id: str | None=None` (line 21)

Generate a deterministic defense result for the simulation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- Contains explicit raise statements; see source for exception types and conditions.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
