# `webui/replay_inspector.py`

[Open source file](../../webui/replay_inspector.py)

## Declared purpose

Compact, evidence-linked inspector shared by Simulation and Attack Replay.

## Imports and dependencies

- `html`
- `src.strategy`
- `streamlit`
- `webui.replay_state`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `_labelvalue` (line 11)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.

### `_firstrows, names` (line 17)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `decision_evidenceevents, selected, strategy=None` (line 21)

Resolve recorded action, response, Q feedback, and the actual next choice.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `render_decision_inspectorevents, selected, strategy=None` (line 135)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains Streamlit/UI rendering or widget calls.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
