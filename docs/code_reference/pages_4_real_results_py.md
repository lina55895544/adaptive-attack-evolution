# `pages/4_Real_Results.py`

[Open source file](../../pages/4_Real_Results.py)

## Declared purpose

Real Results: every value comes from a saved experiment output file.

Nothing on this page is generated for display. When a file is missing, the
page says so and names the command that creates it.

## Imports and dependencies

- `altair`
- `json`
- `networkx`
- `pandas`
- `pathlib`
- `src.network_model`
- `src.timeline`
- `streamlit`
- `sys`
- `webui`
- `webui.analysis`
- `webui.charts`
- `webui.network_map`
- `webui.research_dashboard`
- `webui.tokens`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `_readable_idvalue` (line 37)

Readable labels for display; source identifiers remain in saved data.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.

### `_outcome_labelvalue` (line 42)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_compatibility_keyseed_dir` (line 50)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `cached_seed_dirsroot` (line 72)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `cached_attackseed_dir, scenario` (line 77)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `cached_attack_eventsseed_dir, scenario` (line 87)

Use recorded phases when present; otherwise normalize the saved CSV.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_policy_labelvalue` (line 107)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_reset_dashboard_scope` (line 115)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `cached_trainingseed_dir, variant` (line 124)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `cached_evaluationseed_dir, variant` (line 130)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
