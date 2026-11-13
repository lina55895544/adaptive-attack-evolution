# `src/strategy.py`

[Open source file](../../src/strategy.py)

## Declared purpose

Classify strategy changes from recorded decision events.

Terms used here
---------------
* **Q-value update**: a learning update changed the Q-value of the chosen
  action. This happens after almost every transition while learning is on,
  and it does not by itself mean the agent changed its behaviour.
* **Preferred action**: the action with the strictly highest Q-value at a
  decision state, computed from the Q-values recorded *before* the decision.
  If two or more actions share the highest value there is no preferred action.
* **Choice point**: a decision state with more than one available action.
* **Route**: the action chosen at the first choice point of an attempt.

Criterion (applied per decision state, comparing an attempt with the last
earlier attempt that visited the same state):

1. ``preferred_action_changed``: the unique greedy preference differs from the
   previous visit to the same state, and the current action follows the new
   preference. The record's ``scope`` distinguishes an update within one
   attempt from a change between attempts.
2. ``tie_break_change``: the chosen action differs, but at least one decision
   had no unique preferred action. This is a random tie-break.
3. ``unexplained_choice_change``: the chosen action differs without a changed
   unique preference or a tie. The code reports these for inspection.

A route change is a change in the route chosen at the first choice point of
consecutive attempts. A route change is only a *strategy change* when it is
of kind 1. Exploration is not considered: the attempts analysed here are greedy.
Random exploration (epsilon-greedy training) would be flagged through the
``explored`` field, which the current live and attack runs never set.

Q-value changes without a change of preferred action are reported as
``value_updates_without_preference_change``. They are learning, not a change
of strategy.

## Imports and dependencies

- `collections`
- `src.timeline`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `_state_keyevent` (line 59)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_preferredevent` (line 66)

Unique highest-valued action recorded before the decision, or None.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_is_choice_pointevent` (line 76)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `analyse_strategyevents` (line 80)

Return changes, per-attempt routes and counts from recorded events.

``events`` is a list of event dicts as produced by ``run_session`` or
reconstructed from an experiment log. Only ``decision`` events are used.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_routes_by_attemptdecisions` (line 176)

Chosen action at the first choice point of each attempt.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_route_changesroutes` (line 193)

Attempts whose route differs from the previous attempt's route.

A change is ``learned`` when the new route is the unique preferred action
and the previous attempt's choice was not a tie (so the earlier route was
not a random tie-break either). Otherwise it is a ``tie_break`` change.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
