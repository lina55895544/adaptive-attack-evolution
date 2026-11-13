# `webui/runs.py`

[Open source file](../../webui/runs.py)

## Declared purpose

Saved live runs and the map view derived from recorded events.

A saved run is a folder ``outputs/runs/<run_id>/`` with:

* ``run.json``: scenario, policy, seed, max steps, learning flag, source table
  hash, summary counts and the strategy-change analysis.
* ``events.json``: every recorded event, in ``event_index`` order.

Runs are written only when the analyst presses Save. Nothing is saved
automatically. Experiment outputs under ``outputs/experiments`` are never
written here.

## Imports and dependencies

- `hashlib`
- `json`
- `pathlib`
- `re`
- `src.network_model`
- `src.strategy`
- `src.timeline`
- `time`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `new_run_idlabel='run'` (line 31)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `sha256_ofpath` (line 37)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `summarizeevents` (line 45)

Counts shown next to a run. All numbers come from the recorded events.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `save_runsession, config, root=RUNS_DIR, source_table=None` (line 69)

Write a run to ``root/<run_id>``. Returns the folder path.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.

### `list_runsroot=RUNS_DIR` (line 101)

Saved runs, newest first. Folders without a readable run.json are skipped.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- Contains try/except/finally handling; see source for caught exception types.

### `load_run_eventsfolder` (line 118)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `map_viewevents, attempt, event_index=None, scenario=None, changes=None` (line 123)

Everything the map needs for one attempt at one recorded event.

* ``route``: nodes reached in the attempt up to the selected event
* ``selected_edge``: the transition of the selected event
* ``strategy_edge`` / ``tie_edge``: the selected decision, when it is a
  recorded preferred-action change or a random tie-break
* ``previous_routes``: routes of earlier attempts, faintly drawn
* ``alerts``: sensors with a recorded DETECTED or BLOCKED event so far
* ``observed``: per-node counts of recorded transitions into that node

``changes`` may be passed in when the caller already analysed the events
(``analyse_strategy(events[:index+1])["changes"]``); otherwise it is computed
once for the prefix up to ``event_index``.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
