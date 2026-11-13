# `webui/overview.py`

[Open source file](../../webui/overview.py)

## Declared purpose

Data for the Overview dashboard. Pure functions over recorded event lists.

Definitions (all counted from recorded events, never estimated):
* attempts: ``attempt_end`` events (finished attempts)
* reached database: attempts whose ``attempt_end`` says the database was reached
* detected attempts: attempts with at least one DETECTED or BLOCKED transition
* blocked attempts: attempts with at least one BLOCKED transition
* transitions: ``decision`` events (a transition is not an attempt)

## Imports and dependencies

- `html`
- `src.timeline`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `run_metricsevents` (line 15)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `recent_activityevents, limit=8` (line 46)

The last ``limit`` recorded transitions, oldest first, as display rows.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `timeline_htmlrows` (line 87)

Compact vertical timeline. Text only comes from the rows.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
