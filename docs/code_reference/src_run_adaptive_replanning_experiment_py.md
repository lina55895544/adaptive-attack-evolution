# `src/run_adaptive_replanning_experiment.py`

[Open source file](../../src/run_adaptive_replanning_experiment.py)

## Declared purpose

Reproducible comparison for feedback-driven adaptive replanning v1.

The experiment reuses the existing aae_v3_r2 training tables and conditions.
Each policy writes to a new isolated output tree; historical training results
are read-only. Run with ``python -m src.run_adaptive_replanning_experiment``.

## Imports and dependencies

- `argparse`
- `csv`
- `json`
- `pathlib`
- `src.attack_evolution`
- `src.baseline_policy`
- `src.network_model`
- `src.q_learning_agent`
- `src.session`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `_write_baselineroot, policy_name, policy, *, seed, attempts, max_decisions` (line 26)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.

### `_write_comparisonroot, rows` (line 52)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `run_experimentroot=DEFAULT_ROOT, seeds=DEFAULT_SEEDS, attempts=DEFAULT_ATTEMPTS, max_decisions=10` (line 63)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.
- Contains explicit raise statements; see source for exception types and conditions.

### `_summarizeseed, model_variant, summaries` (line 136)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `mainargv=None` (line 151)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
