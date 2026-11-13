# `src/compare_training_scenarios.py`

[Open source file](../../src/compare_training_scenarios.py)

## Declared purpose

Evaluate the scenario-aware Q-table on training scenarios over several seeds.

Writes ``results.csv`` to the output directory. Legacy run: see README.
Usage: python -m src.compare_training_scenarios [--q-table PATH] [--output-dir DIR]

## Imports and dependencies

- `argparse`
- `csv`
- `pathlib`
- `src.baseline_policy`
- `src.evaluate_agent`
- `src.q_learning_agent`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `compare_training_scenariosq_table_path=DEFAULT_Q_TABLE, output_dir=DEFAULT_OUTPUT_DIR, scenarios=SCENARIOS, seeds=SEEDS, episodes=100` (line 22)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.

### `_fresh_agentq_table_path, seed` (line 63)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `mainargv=None` (line 69)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
