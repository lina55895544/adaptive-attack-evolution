# `src/plot_unseen_results.py`

[Open source file](../../src/plot_unseen_results.py)

## Declared purpose

Charts for multi-seed held-out results (results.csv with a 'seed' column).

Defaults to the legacy run in outputs/unseen_scenario_evaluation. For the
current pipeline use src.plot_evaluation on evaluation_results.csv instead.
Usage: python -m src.plot_unseen_results [results.csv] [output_dir]

## Imports and dependencies

- `matplotlib`
- `matplotlib.pyplot`
- `pandas`
- `pathlib`
- `sys`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `plot_unseen_resultsinput_path=DEFAULT_INPUT, output_dir=None` (line 30)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.
- Contains file read/open calls.
- Contains explicit raise statements; see source for exception types and conditions.

### `mainargv=None` (line 61)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
