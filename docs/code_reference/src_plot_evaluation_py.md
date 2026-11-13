# `src/plot_evaluation.py`

[Open source file](../../src/plot_evaluation.py)

## Declared purpose

Bar charts comparing policies on each scenario, read from evaluation CSV.

Usage: python -m src.plot_evaluation [evaluation_results.csv] [output_dir]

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

### `plot_evaluationinput_path=DEFAULT_INPUT, output_dir=DEFAULT_OUTPUT` (line 36)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.
- Contains file read/open calls.
- Contains explicit raise statements; see source for exception types and conditions.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
