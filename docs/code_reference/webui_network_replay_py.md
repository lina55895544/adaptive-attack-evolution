# `webui/network_replay.py`

[Open source file](../../webui/network_replay.py)

## Declared purpose

Clickable recorded network map for the synchronized replay workspace.

## Imports and dependencies

- `pathlib`
- `streamlit.components.v1`
- `webui.network_map`
- `webui.tokens`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `event_candidatesevents, attempt` (line 14)

Index recorded decisions by the real nodes and directed edges they mention.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `render_network_replaymarkup, events, attempt, selected, key` (line 31)

Render the server-computed topology and return a clicked event selection.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
