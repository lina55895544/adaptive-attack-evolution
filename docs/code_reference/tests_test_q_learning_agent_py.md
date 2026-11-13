# `tests/test_q_learning_agent.py`

[Open source file](../../tests/test_q_learning_agent.py)

## Declared purpose

No docstring is declared for this symbol. See its source for the complete implementation.

## Imports and dependencies

- `dataclasses`
- `json`
- `pathlib`
- `src.q_learning_agent`
- `src.simulation_environment`
- `tempfile`
- `unittest`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

### `class TestQLearningAgent` (line 15)

No docstring is declared for this symbol. See its source for the complete implementation.

- **`test_action_is_allowedself`** (line 17): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_q_value_update_non_terminal_uses_next_maxself`** (line 25): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_terminal_update_ignores_future_valuesself`** (line 48): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_terminal_state_has_no_future_rewardself`** (line 68): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_update_applies_once_per_callself`** (line 85): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_epsilon_decay_respects_minimumself`** (line 97): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_save_and_load_q_tableself`** (line 110): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_load_rejects_legacy_three_field_statesself`** (line 130): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: Contains filesystem/output write calls; inspect this function's call sites before invoking it.
- **`test_get_q_valuesself`** (line 143): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_select_action_with_simulation_stateself`** (line 154): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_state_key_from_live_simulation_matches_tupleself`** (line 183): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_different_scenarios_have_different_state_keysself`** (line 196): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_scenario_agnostic_agent_shares_valuesself`** (line 214): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_malformed_state_is_rejectedself`** (line 231): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Top-level functions

No top-level functions are declared.
## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
