# `tests/test_evaluate_agent.py`

[Open source file](../../tests/test_evaluate_agent.py)

## Declared purpose

No docstring is declared for this symbol. See its source for the complete implementation.

## Imports and dependencies

- `csv`
- `pathlib`
- `src.baseline_policy`
- `src.evaluate_agent`
- `src.q_learning_agent`
- `tempfile`
- `unittest`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

### `class TestEvaluateAgent` (line 13)

No docstring is declared for this symbol. See its source for the complete implementation.

- **`test_random_baseline_evaluationself`** (line 15): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_fixed_baseline_evaluationself`** (line 31): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_q_learning_evaluation_returns_valid_metricsself`** (line 45): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_evaluation_does_not_update_q_tableself`** (line 63): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_evaluation_is_reproducible_for_same_seedself`** (line 77): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_run_full_evaluation_writes_all_policiesself`** (line 89): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_missing_q_table_raises_clear_errorself`** (line 116): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Top-level functions

No top-level functions are declared.
## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
