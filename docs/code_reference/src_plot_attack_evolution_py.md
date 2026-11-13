# `src/plot_attack_evolution.py`

[Open source file](../../src/plot_attack_evolution.py)

## Declared purpose

Charts for one attack-evolution run, read from attempt_log.csv.

Usage: python -m src.plot_attack_evolution [attempt_log.csv] [output_dir]

## Imports and dependencies

- `csv`
- `matplotlib`
- `matplotlib.pyplot`
- `pathlib`
- `sys`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `plot_attack_evolutioninput_path=DEFAULT_INPUT, output_dir=None` (line 22)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.
- Contains explicit raise statements; see source for exception types and conditions.

### `mainargv=None` (line 84)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
