# `tests/test_webui_analysis.py`

[Open source file](../../tests/test_webui_analysis.py)

## Declared purpose

No docstring is declared for this symbol. See its source for the complete implementation.

## Imports and dependencies

- `pandas`
- `webui.analysis`
- `webui.charts`
- `webui.network_map`
- `webui.replay`
- `webui.replay_inspector`
- `webui.replay_state`
- `webui.timeline_graph`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `_decisionindex, source, target, allowed, *, outcome='NOT_DETECTED', **fields` (line 15)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_path_analysis_keeps_revisits_and_does_not_enter_blocked_destination` (line 31)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_q_evolution_distinguishes_value_update_from_greedy_preference_change` (line 53)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_compact_replay_isolates_attempt_and_points_to_latest_recorded_phase` (line 70)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_compact_replay_preserves_pending_and_detected_successful_decision` (line 91)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_connected_timeline_groups_recorded_decision_phases_in_order` (line 110)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_dashboard_helpers_report_recorded_activity_and_sensor_denominators` (line 136)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_results_helpers_keep_blocked_edge_out_of_visited_route_and_map_counts` (line 155)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_multi_attempt_timeline_builds_stacked_lanes_with_variable_lengths` (line 181)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_decision_marker_prioritizes_block_and_attaches_detection_and_q_evidence` (line 219)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_incomplete_lane_has_no_synthetic_terminal_or_reward` (line 263)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_feedback_inspector_links_block_q_update_and_the_actual_next_choice` (line 281)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_shared_replay_selection_normalizes_attempt_and_event_without_mixing_runs` (line 311)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_activity_and_q_charts_include_recorded_markers_tooltips_and_axes` (line 325)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
