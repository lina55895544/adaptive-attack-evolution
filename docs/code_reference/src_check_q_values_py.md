# `src/check_q_values.py`

[Open source file](../../src/check_q_values.py)

## Declared purpose

Print the learned Q-values at the route decision for each training scenario.

Usage: python -m src.check_q_values [--q-table PATH]

## Imports and dependencies

- `argparse`
- `src.q_learning_agent`
- `src.simulation_environment`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `check_route_valuesq_table_path=DEFAULT_Q_TABLE, scenarios=SCENARIOS` (line 16)

Return {scenario: (q_values, selected_action)} at web_server.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `mainargv=None` (line 44)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
