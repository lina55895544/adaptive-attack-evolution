# `tests/test_timeline_search.py`

[Open source file](../../tests/test_timeline_search.py)

## Declared purpose

Timeline search and filter behaviour: pure helper and the page's controls.

## Imports and dependencies

- `pathlib`
- `pytest`
- `src.timeline`
- `streamlit.testing.v1`
- `webui.sources`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `_events` (line 15)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_empty_query_keeps_every_event` (line 27)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_query_matches_node_names_and_attempt_numbers` (line 31)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_query_that_matches_nothing_returns_empty_list` (line 38)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_timeline` (line 42)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_captionsat` (line 50)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_search_narrows_the_count_and_reset_restores_it` (line 54)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains Streamlit/UI rendering or widget calls.

### `test_first_and_last_move_within_the_filtered_sequence` (line 69)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains Streamlit/UI rendering or widget calls.

### `test_selection_that_is_filtered_out_moves_to_a_valid_event` (line 81)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains Streamlit/UI rendering or widget calls.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
