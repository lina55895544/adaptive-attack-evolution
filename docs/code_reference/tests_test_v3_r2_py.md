# `tests/test_v3_r2.py`

[Open source file](../../tests/test_v3_r2.py)

## Declared purpose

No docstring is declared for this symbol. See its source for the complete implementation.

## Imports and dependencies

- `collections`
- `json`
- `networkx`
- `pytest`
- `src.baseline_policy`
- `src.defense_model`
- `src.network_model`
- `src.q_learning_agent`
- `src.run_experiments`
- `src.session`
- `src.simulation_environment`
- `src.timeline`
- `webui.network_map`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `test_aae_v3_r2_has_the_approved_24_directed_edges_and_79_simple_paths` (line 23)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_cycle_revisits_are_recorded_and_stop_at_the_decision_limit` (line 40)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_learning_logs_cycle_edges_and_blocked_transition_keeps_originmonkeypatch` (line 63)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_circular_map_and_timeline_keep_r2_directionality` (line 122)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_r2_preserves_sensor_c_behavior_and_separates_experiment_outputstmp_path` (line 146)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains file read/open calls.

### `test_fixed_baseline_uses_documented_priority_not_edge_order` (line 183)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
