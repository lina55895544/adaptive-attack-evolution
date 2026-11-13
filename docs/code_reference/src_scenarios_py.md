# `src/scenarios.py`

[Open source file](../../src/scenarios.py)

## Declared purpose

Defense scenarios for training and for held-out testing.

The probability values are an initial proposal. The team (together with the
Evaluation owner) should confirm them BEFORE any experiment is run.

## Imports and dependencies

- `dataclasses`
- `src.defense_model`
- `src.network_model`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

### `class DefenseScenario` (line 15)

No docstring is declared for this symbol. See its source for the complete implementation.

No methods declared.

## Top-level functions

### `_scenarioname, split, sensor_a, sensor_b, boost=0.0, description=''` (line 23)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `get_scenarioname` (line 79)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- Contains explicit raise statements; see source for exception types and conditions.

### `build_defensename, seed=None, topology_id='aae_v1', sensor_c_enabled=False, sensor_c_detect_prob=0.5, sensor_c_block_prob=0.2` (line 86)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
