# `webui/q_lab.py`

[Open source file](../../webui/q_lab.py)

## Declared purpose

Single-update calculator for the Q-Learning Lab.

The update itself is computed by ``QLearningAgent.update``. This module only
arranges the inputs, and it also computes the intermediate terms so the page
can show them. The result is checked against the agent's answer.

## Imports and dependencies

- `src.q_learning_agent`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `compute_updatecurrent_q, reward, alpha, gamma, next_max, terminal` (line 11)

Return the intermediate terms and the agent's new Q-value.

``next_max`` is ignored when ``terminal`` is True, matching the agent rule
that a terminal move has no future value.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- Contains explicit raise statements; see source for exception types and conditions.

### `repeated_updatescurrent_q, reward, alpha, gamma, next_max, terminal, steps` (line 56)

Apply the same transition ``steps`` times with the agent's update.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- Contains explicit raise statements; see source for exception types and conditions.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
