# `webui/replay_state.py`

[Open source file](../../webui/replay_state.py)

## Declared purpose

Shared normalization helpers for event selection in synchronized replays.

## Imports and dependencies

- No imports.

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `event_orderevent` (line 4)

Return the source event's recorded order without inventing a timestamp.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `attempt_idsevents` (line 9)

Stable, sorted attempt identifiers present in a recorded event sequence.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `resolve_selectionevents, attempt=None, event_index=None` (line 15)

Normalize an attempt/event pair to a real event in the supplied recording.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `event_positionevents, attempt, event_index` (line 33)

Return the list position for an exact selected event, or None if absent.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
