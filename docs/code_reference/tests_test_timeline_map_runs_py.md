# `tests/test_timeline_map_runs.py`

[Open source file](../../tests/test_timeline_map_runs.py)

## Declared purpose

Timeline, network map and saved runs reconstruct the recorded events exactly.

## Imports and dependencies

- `json`
- `pandas`
- `pathlib`
- `pytest`
- `re`
- `src.attack_evolution`
- `src.network_model`
- `src.q_learning_agent`
- `src.session`
- `src.timeline`
- `webui.network_map`
- `webui.runs`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `_decisionsevents` (line 26)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_timeline_from_attempt_log_matches_the_engine_tracetmp_path` (line 30)

Rebuilding events from the CSV log gives the same transitions as the engine.

**Static side-effect/error scan:**
- Contains file read/open calls.

### `test_attempt_path_reconstructs_the_route_and_block` (line 59)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_filters_keep_only_requested_events` (line 77)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_map_nodes_come_from_the_network_model_and_have_distinct_positions` (line 90)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_v2_map_uses_all_engine_nodes_without_collisions` (line 99)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.

### `test_node_states_only_mark_what_the_events_show` (line 109)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_sensor_alert_is_drawn_only_when_recorded` (line 120)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_map_view_of_a_blocked_attempt_shows_the_block` (line 129)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_timeline_does_not_reveal_defense_result_before_response_event` (line 153)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_pending_decision_highlights_the_requested_edge_without_showing_a_response` (line 170)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_saved_run_round_trips_and_is_never_overwrittentmp_path` (line 192)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains file read/open calls.

### `test_listing_skips_folders_without_run_jsontmp_path` (line 211)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.

### `test_playback_source_is_the_recorded_sequence_not_a_new_runtmp_path` (line 216)

Replaying saved events yields exactly the events that were saved.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
