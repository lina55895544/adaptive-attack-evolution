# `webui/timeline_helpers.py`

[Open source file](../../webui/timeline_helpers.py)

## Declared purpose

Shared display helpers for recorded Q-value updates.

## Imports and dependencies

- `src.timeline`
- `streamlit`
- `webui`
- `webui.sources`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `learning_eventsevents` (line 10)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `recorded_update_panelmax_sources=10` (line 14)

Show one recorded Q-value update, taken from a real recorded source.

The values come from the event itself. When the source does not store the
future value, the panel says the update cannot be recomputed.

**Static side-effect/error scan:**
- Contains Streamlit/UI rendering or widget calls.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
