# `src/baseline_policy.py`

[Open source file](../../src/baseline_policy.py)

## Declared purpose

No docstring is declared for this symbol. See its source for the complete implementation.

## Imports and dependencies

- `random`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

### `class RandomBaselinePolicy` (line 20)

No docstring is declared for this symbol. See its source for the complete implementation.

- **`__init__self, seed=42`** (line 21): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`select_actionself, state, available_actions`** (line 24): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees. Contains explicit raise statements; see source for exception types and conditions.
### `class FixedBaselinePolicy` (line 32)

No docstring is declared for this symbol. See its source for the complete implementation.

- **`select_actionself, state, available_actions`** (line 33): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees. Contains explicit raise statements; see source for exception types and conditions.

## Top-level functions

No top-level functions are declared.
## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
