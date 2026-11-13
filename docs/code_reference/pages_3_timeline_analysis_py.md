# `pages/3_Timeline_Analysis.py`

[Open source file](../../pages/3_Timeline_Analysis.py)

## Declared purpose

Event-driven investigation workspace for one recorded simulation run.

## Imports and dependencies

- `html`
- `json`
- `pandas`
- `pathlib`
- `src.strategy`
- `src.timeline`
- `streamlit`
- `sys`
- `webui`
- `webui.analysis`
- `webui.charts`
- `webui.network_map`
- `webui.replay`
- `webui.replay_inspector`
- `webui.replay_state`
- `webui.research_dashboard`
- `webui.runs`
- `webui.sources`
- `webui.timeline_graph`
- `webui.tokens`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `_replay_state_keysource_key` (line 42)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_event_indexevent` (line 95)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_first_event_indexattempt_number` (line 100)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_attempt_changedsource_key` (line 105)

Update canonical replay selection before widgets are instantiated.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_attempt_eventsattempt_number` (line 153)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_jump_to_eventattempt_number, event_index` (line 157)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_move_replay_eventsource_key, attempt_number, indices, offset` (line 169)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_reset_replay_eventsource_key, attempt_number, indices` (line 181)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_scrubber_changedsource_key, attempt_number, slider_key` (line 190)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_render_replay` (line 199)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.
- Contains Streamlit/UI rendering or widget calls.

### `_render_path_analysis` (line 317)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.
- Contains Streamlit/UI rendering or widget calls.

### `_render_defender_insights` (line 437)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.
- Contains Streamlit/UI rendering or widget calls.

### `_render_q_evolution` (line 693)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.
- Contains Streamlit/UI rendering or widget calls.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
