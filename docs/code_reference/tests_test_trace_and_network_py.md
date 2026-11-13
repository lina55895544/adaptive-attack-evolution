# `tests/test_trace_and_network.py`

[Open source file](../../tests/test_trace_and_network.py)

## Declared purpose

Step traces come from the real engine; the topology view reflects them.

## Imports and dependencies

- `src.defense_model`
- `src.network_model`
- `src.q_learning_agent`
- `src.simulation_environment`
- `src.trace`
- `webui.network_map`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

### `class GoToServerB` (line 11)

Policy that prefers server_b whenever it is available.

- **`select_actionself, state, actions`** (line 14): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
### `class AlwaysFirst` (line 18)

No docstring is declared for this symbol. See its source for the complete implementation.

- **`select_actionself, state, actions`** (line 19): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Top-level functions

### `test_trace_steps_match_direct_engine_run` (line 23)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_trace_is_reproducible_and_does_not_update_agent` (line 43)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_trace_retries_blocked_transition_until_safety_capmonkeypatch` (line 54)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_trace_rejects_invalid_max_steps` (line 74)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- Contains explicit raise statements; see source for exception types and conditions.
- Contains try/except/finally handling; see source for caught exception types.

### `test_map_includes_every_node_of_the_model` (line 82)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
