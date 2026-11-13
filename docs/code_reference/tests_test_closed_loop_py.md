# `tests/test_closed_loop.py`

[Open source file](../../tests/test_closed_loop.py)

## Declared purpose

Closed-loop behaviour: blocking, attempts, persistence and state keys.

## Imports and dependencies

- `src.defense_model`
- `src.q_learning_agent`
- `src.rewards`
- `src.simulation_environment`
- `unittest`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

### `class TestBlockedTransitions` (line 20)

No docstring is declared for this symbol. See its source for the complete implementation.

- **`setUpself`** (line 22): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_blocked_transition_does_not_reach_destinationself`** (line 30): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_blocked_attempt_stays_active_until_safety_capself`** (line 44): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_detected_transition_is_allowedself`** (line 57): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_database_reached_is_recordedself`** (line 66): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_new_attempt_can_start_after_blockself`** (line 75): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
### `class TestPersistenceAcrossAttempts` (line 92)

No docstring is declared for this symbol. See its source for the complete implementation.

- **`test_q_table_survives_environment_resetself`** (line 94): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_feedback_from_previous_attempt_reaches_next_decisionself`** (line 109): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
### `class TestStateKeyConsistency` (line 145)

No docstring is declared for this symbol. See its source for the complete implementation.

- **`test_same_state_gives_same_key_for_every_callerself`** (line 147): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_scenarios_do_not_share_keysself`** (line 160): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Top-level functions

### `alwaysoutcome` (line 11)

Defense stub that returns the same outcome for every transition.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
