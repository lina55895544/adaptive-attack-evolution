# `tests/test_unseen_scenarios.py`

[Open source file](../../tests/test_unseen_scenarios.py)

## Declared purpose

No docstring is declared for this symbol. See its source for the complete implementation.

## Imports and dependencies

- `csv`
- `pathlib`
- `src.evaluate_agent`
- `src.q_learning_agent`
- `src.scenarios`
- `tempfile`
- `unittest`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

### `class TestHeldOutScenarios` (line 14)

No docstring is declared for this symbol. See its source for the complete implementation.

- **`test_evaluation_uses_held_out_scenariosself`** (line 16): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_held_out_scenarios_are_not_training_scenariosself`** (line 19): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_scenario_aware_table_has_no_held_out_entriesself`** (line 24): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_full_evaluation_covers_every_held_out_scenarioself`** (line 34): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Top-level functions

No top-level functions are declared.
## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
