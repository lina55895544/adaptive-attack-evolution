# `tests/test_ui_pages.py`

[Open source file](../../tests/test_ui_pages.py)

## Declared purpose

Streamlit app: pages render, controls work, and missing data is explained.

## Imports and dependencies

- `pathlib`
- `streamlit.testing.v1`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `_appentered=True` (line 18)

Run the app. By default the landing has been passed, as a user would do.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_textat` (line 25)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains Streamlit/UI rendering or widget calls.

### `test_landing_screen_has_one_entry_button_and_no_navigation` (line 34)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains Streamlit/UI rendering or widget calls.

### `test_enter_button_opens_the_platform` (line 44)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains Streamlit/UI rendering or widget calls.

### `test_navigation_exposes_the_six_sections` (line 52)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_every_page_renders_without_exception` (line 60)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_simulation_does_not_run_until_asked` (line 67)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_simulation_run_button_starts_the_engine_and_shows_first_event` (line 75)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains Streamlit/UI rendering or widget calls.

### `test_simulation_policy_without_table_is_explained_not_faked` (line 89)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_network_map_page_is_gone_and_not_in_navigation` (line 98)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains file read/open calls.

### `test_overview_shows_status_metrics_and_empty_state` (line 103)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_theme_defaults_to_dark_and_persists_across_pages` (line 113)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_timeline_selection_moves_through_events` (line 123)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains Streamlit/UI rendering or widget calls.

### `test_real_results_has_four_research_tabs_and_handles_missing_foldertmp_path` (line 137)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains Streamlit/UI rendering or widget calls.

### `test_real_results_partial_folder_shows_missing_messagestmp_path` (line 152)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.

### `test_method_lab_is_labelled_as_teaching_tool_and_checks_itself` (line 169)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains Streamlit/UI rendering or widget calls.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
