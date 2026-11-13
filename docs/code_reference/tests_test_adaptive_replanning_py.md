# `tests/test_adaptive_replanning.py`

[Open source file](../../tests/test_adaptive_replanning.py)

## Declared purpose

No docstring is declared for this symbol. See its source for the complete implementation.

## Imports and dependencies

- `json`
- `networkx`
- `pytest`
- `src.adaptive_replanner`
- `src.attack_evolution`
- `src.defense_model`
- `src.network_model`
- `src.provenance`
- `src.q_learning_agent`
- `src.session`
- `src.simulation_environment`
- `webui.timeline_graph`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `write_q_tablepath, values` (line 21)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.

### `deterministic_defenseblocked_sensors=(), block_once=False` (line 30)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_planner_avoids_observed_block_and_only_returns_simple_legal_paths` (line 53)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_blocked_route_replans_to_alternative_and_records_full_cycletmp_path, monkeypatch` (line 79)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains file read/open calls.

### `test_multiple_blocks_replan_again_and_stop_at_decision_limittmp_path, monkeypatch` (line 123)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains file read/open calls.

### `test_only_route_is_retried_after_block_without_inventing_an_edgetmp_path, monkeypatch` (line 151)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains file read/open calls.

### `test_q_learning_persists_across_attempts_and_changes_next_attempt_choicetmp_path, monkeypatch` (line 193)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains file read/open calls.

### `test_successful_path_is_not_perturbed_when_no_block_occurstmp_path, monkeypatch` (line 221)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains file read/open calls.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
