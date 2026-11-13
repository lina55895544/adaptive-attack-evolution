# `webui/timeline_graph.py`

[Open source file](../../webui/timeline_graph.py)

## Declared purpose

Graphical event timeline: a Streamlit custom component with a plain HTML/SVG front end.

The front end lives in ``webui/components/timeline/index.html``. It needs no build
step. Python sends the filtered events grouped by attempt; the browser sends back the
index of the marker that was clicked (or the arrow key pressed). Clicks become real
Streamlit component values, so the selected event lives in session state like every
other control.

Each marker's kind comes only from recorded fields: the event type, the defense
outcome, ``reached_database`` on an attempt end, and ``learning_update`` on a
decision. Nothing is estimated.

## Imports and dependencies

- `pathlib`
- `src.strategy`
- `src.timeline`
- `streamlit.components.v1`
- `webui.tokens`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `_kindevent` (line 36)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_attempt_summariesall_events` (line 55)

Attempt-end facts for every attempt in the full run, whatever the filters are.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_outcome_textend` (line 64)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `build_lanesall_events, visible_events, highlight_indices=None` (line 73)

Group the supplied chronological events; filters only dim non-matches.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `timeline_graphall_events, visible_events, selected, key, legend=True, highlight_indices=None` (line 112)

Render the graph. Returns ``{"index", "nonce"}`` for the latest click, or None.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_phase_kindevent` (line 125)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `build_timelineevents, attempt, highlight_indices=None, strategy_indices=None` (line 160)

Create an ordered, decision-grouped timeline from this attempt's real events.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.
- Contains try/except/finally handling; see source for caught exception types.

### `build_timeline_lanesevents, selected_attempt=None, selected_index=None, highlight_indices=None, strategy_indices=None` (line 237)

Build evidence-backed swimlanes with one main marker per decision.

Decision, defense, and learning records remain attached as ordered phases. The
returned primary marker is the most meaningful recorded outcome; auxiliary
badges retain their own event indexes so they can be selected precisely.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.

### `timeline_swimlanesevents, selected_attempt, selected_index, key, highlight_indices=None, strategy_indices=None` (line 472)

Render the multi-attempt connected swimlane component.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `attempt_timelineevents, attempt, selected, key, highlight_indices=None` (line 490)

Compatibility wrapper for a single-attempt connected timeline.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `inspector_pairsevent` (line 495)

Recorded fields of the selected event as (label, value) pairs.

Missing values read "Not available". A value of zero is printed as zero.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
