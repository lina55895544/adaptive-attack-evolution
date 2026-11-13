# `tests/test_loso_protocol.py`

[Open source file](../../tests/test_loso_protocol.py)

## Declared purpose

The leave-one-scenario-out protocol cannot leak the held-out scenario into training.

## Imports and dependencies

- `json`
- `pytest`
- `src.baseline_policy`
- `src.evaluate_agent`
- `src.loso`
- `src.q_learning_agent`
- `src.scenarios`
- `src.training`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `test_three_folds_each_holding_out_one_training_scenario` (line 23)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_training_on_a_fold_writes_only_training_scenario_namestmp_path` (line 32)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_training_refuses_held_out_and_unknown_scenariostmp_path` (line 45)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_training_starts_from_an_empty_table_and_ignores_files_on_disktmp_path` (line 54)

A stale table with held-out keys in the output folder must not be read.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.

### `test_held_out_test_scenarios_are_never_training_scenarios` (line 67)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_fold_evaluation_is_on_the_held_out_scenario_onlytmp_path` (line 71)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_fold_tables_are_saved_and_reloaded_for_evaluationtmp_path` (line 83)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains file read/open calls.

### `test_per_episode_protocol_reproduces_evaluate_policy_scores` (line 94)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_random_baseline_matches_evaluate_policy_per_episode` (line 104)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_route_invariance_is_computed_from_the_sensors` (line 111)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_always_route_policy_takes_its_route_when_available` (line 117)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_fold_results_are_reproducibletmp_path` (line 124)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_online_adaptation_is_separate_and_reproducible` (line 134)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
