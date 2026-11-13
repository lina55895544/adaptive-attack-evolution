# `tests/test_strategy.py`

[Open source file](../../tests/test_strategy.py)

## Declared purpose

The strategy criterion separates learning, tie-breaks and real route changes.

## Imports and dependencies

- `pathlib`
- `pytest`
- `src.q_learning_agent`
- `src.session`
- `src.strategy`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `decisionindex, attempt, chosen, q_before, learning=True, q_after=None, is_tie=False` (line 15)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_value_update_without_preference_change_is_not_a_strategy_change` (line 38)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_preferred_action_change_followed_by_choice_is_a_strategy_change` (line 51)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_preference_change_after_blocked_retry_is_within_attempt` (line 71)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_tie_break_route_change_is_not_called_a_learned_change` (line 117)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_route_unchanged_reports_no_route_change` (line 132)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_end_to_end_route_change_is_a_recorded_policy_decision` (line 144)

A real session where learning switches the route after blocks.

Seed 2026, agnostic table, a_strong_b_weak: the trained table prefers
internal_server, learning moves the preference to server_b, and the
chosen route follows it. Skipped if the saved table is absent.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_fixed_route_never_reports_a_change_on_a_stable_table` (line 169)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
