# `tests/test_visual_pages.py`

[Open source file](../../tests/test_visual_pages.py)

## Declared purpose

Diagram, chart and page helpers for the redesigned Overview, Real Results and Method pages.

## Imports and dependencies

- `pandas`
- `pathlib`
- `re`
- `streamlit.testing.v1`
- `webui.charts`
- `webui.diagrams`
- `webui.tokens`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `test_feedback_loop_has_four_steps_and_a_moving_signal` (line 16)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_svg_contains_no_hard_coded_palette_values` (line 24)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_pipeline_names_the_three_stages_and_their_modules` (line 29)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_policy_colours_are_fixed_per_family` (line 36)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_bar_chart_builds_with_error_bars_and_labels` (line 43)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_outcome_colours_cover_every_outcome` (line 51)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_evidence_strip_renders_each_claim` (line 55)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_redesigned_pages_render_without_exceptions` (line 60)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_changing_speed_does_not_pause_playback` (line 69)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains Streamlit/UI rendering or widget calls.

### `test_clicking_a_graph_marker_moves_the_cursor_and_pauses` (line 85)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains Streamlit/UI rendering or widget calls.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
