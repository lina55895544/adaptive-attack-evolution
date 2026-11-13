# `webui/viewer.py`

[Open source file](../../webui/viewer.py)

## Declared purpose

Viewer for a simulation that unfolds event by event.

Two sources feed the same viewer:

* a **live run**: a ``SessionStream`` from ``src.session``. Each tick asks the
  engine for the next event(s). The engine computes an event only when the
  viewer asks for it, so what is shown is what the engine has produced so far.
* a **recorded run**: a finished list of events (from ``outputs/runs``).
  Playback moves a cursor through that list. It never calls the engine.

Map, timeline, status and strategy panels all read the same cursor, so they
stay synchronised by construction.

Updates happen inside a Streamlit fragment. A tick reruns only the viewer
fragment. Play and Pause rerun the whole page, because only a full run can
start or stop the periodic fragment timer.

## Imports and dependencies

- `datetime`
- `src.strategy`
- `src.timeline`
- `streamlit`
- `webui`
- `webui.network_map`
- `webui.network_replay`
- `webui.replay_inspector`
- `webui.replay_state`
- `webui.runs`
- `webui.timeline_graph`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `_view` (line 50)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `start_livefactory, config, label, badge='LIVE ENGINE'` (line 54)

Begin a live run. ``factory()`` must return a fresh ``SessionStream``.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `session_run_sources` (line 85)

Return session-only run records, newest first, without copying events.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `timeline_handoffview` (line 95)

Build the exact source/attempt/event handoff for the visible cursor.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `load_playbackevents, config, label, badge='RECORDED RUN'` (line 110)

Show a finished, recorded sequence. Nothing is recomputed.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `clear` (line 132)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `run_statusview` (line 136)

One of: ready, running, paused, completed, failed.

``ready``: a live run with no event yet. ``completed``: the engine finished
(or the recorded sequence reached its end). ``failed``: the engine raised.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_pullview, count` (line 156)

Ask the live engine for up to ``count`` more events.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- Contains try/except/finally handling; see source for caught exception types.

### `_at_endview` (line 179)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `step_forwardview` (line 183)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `step_backview` (line 193)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `restartview` (line 198)

Start a new identified live run, or rewind a recorded playback.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `simulation_run_labelconfig` (line 218)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.

### `_tickview` (line 225)

Advance by ``per_tick`` events while playing.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `renderview_key=VIEW_KEY` (line 247)

Render the viewer. The body is always a fragment; its timer runs only while playing.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_body` (line 257)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains Streamlit/UI rendering or widget calls.

### `_slider_moved` (line 343)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_statusview` (line 354)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains Streamlit/UI rendering or widget calls.

### `_map_and_panelsview` (line 397)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_replay_detailsview` (line 431)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains Streamlit/UI rendering or widget calls.

### `_apply_graph_clickview` (line 459)

Legacy component values are intentionally ignored by the replay view.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_event_panelevent, analysis, events` (line 464)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_strategy_panelanalysis` (line 468)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains Streamlit/UI rendering or widget calls.

### `_node_inspectorview, view_info, current` (line 483)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains Streamlit/UI rendering or widget calls.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
