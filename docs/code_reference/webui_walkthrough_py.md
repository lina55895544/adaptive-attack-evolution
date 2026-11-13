# `webui/walkthrough.py`

[Open source file](../../webui/walkthrough.py)

## Declared purpose

Illustrative six-stage walkthrough (ported from the team's original demo).

Every stage here is a hand-written narrative. Nothing on this view is produced
by the simulation or the agent. It is kept as a teaching aid and is labelled
ILLUSTRATIVE wherever it appears.

## Imports and dependencies

- `streamlit`
- `webui.theme`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `_nodecol_map, key, x, y, w, h, title, sub=None, default=IDLE` (line 94)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_stage_svgstage` (line 111)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `render_walkthrough` (line 141)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains Streamlit/UI rendering or widget calls.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
