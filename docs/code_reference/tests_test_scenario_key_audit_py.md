# `tests/test_scenario_key_audit.py`

[Open source file](../../tests/test_scenario_key_audit.py)

## Declared purpose

Facts about the scenario-aware Q-table on held-out scenarios.

These tests pin down what the evaluation actually does. They do not assert that
Q-learning is better or worse than the baselines. The held-out scores are equal to
Random because the table has no entries for those scenarios, so the greedy choice
is a uniform tie-break drawn from the same random stream.

## Imports and dependencies

- `pytest`
- `src.audit_scenario_keys`
- `src.baseline_policy`
- `src.evaluate_agent`
- `src.q_learning_agent`
- `src.session`
- `src.simulation_environment`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `trained` (line 22)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_table_keys_contain_only_training_scenario_namestrained` (line 28)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_training_and_evaluation_build_the_same_key_formattrained` (line 35)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_held_out_decisions_have_no_table_entries` (line 49)

Every decision made on a held-out scenario is an unseen state.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_held_out_q_values_are_zero_so_choices_are_uniform_tiestrained` (line 60)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_q_learning_and_random_make_identical_choices_on_held_outscenario` (line 72)

Same random stream, same tie list: identical actions in every episode.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_identical_scores_on_held_out_match_random_exactlytrained` (line 84)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_in_distribution_policy_is_different_from_randomtrained` (line 95)

Legacy table behavior is not evidence for the v2 state definition.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_legacy_shared_agent_reproduces_the_old_scores` (line 108)

The 72/76/99/94 values in outputs/evaluation_multiscenario came from one agent
shared across scenarios, which carries its random stream from one scenario to the next.
Re-running that procedure reproduces the old numbers exactly.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_session_stream_uses_the_same_keys_as_evaluationtrained` (line 115)

The live engine and the evaluation read the same key format.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
