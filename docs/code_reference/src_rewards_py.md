# `src/rewards.py`

[Open source file](../../src/rewards.py)

## Declared purpose

Single reward function shared by training, evaluation and attack evolution.

Reward is assigned to the transition that was actually attempted:

* BLOCKED          -> -5.0  (transition rejected; attempt continues)
* DETECTED         -> -1.0  (transition allowed, but the defense saw it)
* NOT_DETECTED     -> +1.0  (transition allowed, unseen by the defense)
* allowed transition into the database -> +10.0 bonus on top of the above

A blocked transition never reaches its destination, so it never receives
the database bonus.

## Imports and dependencies

- `src.defense_model`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `transition_rewardoutcome, transition_allowed, next_node, feedback_mode='full'` (line 25)

Return the reward for one attempted transition.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `reward_componentsoutcome, transition_allowed, next_node, feedback_mode='full'` (line 30)

Return named reward terms so an event log can audit the total.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- Contains explicit raise statements; see source for exception types and conditions.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
