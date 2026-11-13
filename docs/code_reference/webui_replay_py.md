# `webui/replay.py`

[Open source file](../../webui/replay.py)

## Declared purpose

Shared compact attack replay controls and map projection.

The map and event strip consume the same recorded event sequence. The strip
projects decision phases into one chronological item while preserving the raw
event index used by the event inspector and map.

## Imports and dependencies

- `src.timeline`
- `streamlit`
- `webui.network_map`
- `webui.network_replay`
- `webui.runs`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `compact_attempt_eventsevents, attempt` (line 16)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `render_event_stripevents, attempt, selected_index, key_prefix, *, columns=3, in_progress=False` (line 46)

Render one compact, wrapping event strip; return the selected raw index.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.
- Contains Streamlit/UI rendering or widget calls.

### `render_replay_mapevents, attempt, event_index, scenario, topology_id, config=None, changes=None` (line 92)

Render the shared event-derived network map used by both replay pages.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
