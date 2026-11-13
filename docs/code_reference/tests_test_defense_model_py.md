# `tests/test_defense_model.py`

[Open source file](../../tests/test_defense_model.py)

## Declared purpose

No docstring is declared for this symbol. See its source for the complete implementation.

## Imports and dependencies

- `dataclasses`
- `src.defense_model`
- `unittest`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

### `class TestDefenseModel` (line 12)

No docstring is declared for this symbol. See its source for the complete implementation.

- **`test_detected_eventself`** (line 14): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_blocked_eventself`** (line 24): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_not_detected_eventself`** (line 35): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_result_contains_outcomeself`** (line 48): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
### `class TestSensorProfile` (line 54)

No docstring is declared for this symbol. See its source for the complete implementation.

- **`test_valid_profile_is_createdself`** (line 56): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_boundary_values_are_allowedself`** (line 62): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_invalid_probability_is_rejectedself`** (line 66): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_profile_is_immutableself`** (line 73): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
### `class TestDefenseModelDecisions` (line 93)

No docstring is declared for this symbol. See its source for the complete implementation.

- **`test_no_sensor_is_not_detectedself`** (line 95): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_unknown_sensor_is_rejectedself`** (line 103): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_certain_detection_and_block_gives_blockedself`** (line 109): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_certain_detection_without_block_gives_detectedself`** (line 117): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_zero_detection_gives_not_detectedself`** (line 125): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_same_seed_gives_same_decisionsself`** (line 133): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_reset_with_seed_repeats_decisionsself`** (line 142): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
### `class TestDetectionBoost` (line 152)

No docstring is declared for this symbol. See its source for the complete implementation.

- **`detect_onceself, model`** (line 154): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_invalid_boost_is_rejectedself`** (line 161): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_no_boost_before_first_detectionself`** (line 168): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_boost_applies_after_detectionself`** (line 173): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_boost_is_capped_at_oneself`** (line 180): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_reset_clears_boostself`** (line 187): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_default_boost_changes_nothingself`** (line 195): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Top-level functions

### `make_modeldetect, block, seed=0` (line 79)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `make_modeldetect, block, seed=0, boost=0.0` (line 86)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
