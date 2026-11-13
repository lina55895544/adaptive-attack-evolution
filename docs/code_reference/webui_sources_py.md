# `webui/sources.py`

[Open source file](../../webui/sources.py)

## Declared purpose

Choose an event source for the map, timeline and analysis pages.

Two kinds of source produce the same event list:

* ``run``: a saved live run in ``outputs/runs`` (RECORDED RUN). Its events
  were written by the engine.
* ``historical``: an attack-evolution attempt log in ``outputs/experiments``
  (HISTORICAL RESULTS). Events are rebuilt from the CSV rows.

Both are recorded data. Neither is re-simulated.

## Imports and dependencies

- `json`
- `pandas`
- `pathlib`
- `src.timeline`
- `webui`
- `webui.runs`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `_read_jsonpath` (line 23)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- Contains try/except/finally handling; see source for caught exception types.

### `source_optionsresults_root=None, session_runs=()` (line 31)

List of source descriptors, saved runs first, then recorded experiments.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.

### `load_sourceoption` (line 120)

Return {events, scenario, config, badge, note} or raise ValueError.

**Static side-effect/error scan:**
- Contains file read/open calls.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
