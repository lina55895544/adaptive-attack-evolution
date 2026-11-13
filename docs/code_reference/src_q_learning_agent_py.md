# `src/q_learning_agent.py`

[Open source file](../../src/q_learning_agent.py)

## Declared purpose

No docstring is declared for this symbol. See its source for the complete implementation.

## Imports and dependencies

- `json`
- `pathlib`
- `random`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

### `class QLearningAgent` (line 12)

Tabular Q-learning agent.

Current state keys are 4-tuples ``(scenario, node, defense_mode, progress_steps)``.
``scenario`` is the real scenario name when ``scenario_aware`` is True
(the default), and ``ANY_SCENARIO`` otherwise. Every caller converts
states through ``state_key`` so that training, evaluation and attack
evolution always address the same table entries.

- **`__init__self, alpha=0.1, gamma=0.95, epsilon=1.0, epsilon_min=0.05, epsilon_decay=0.995, seed=42, scenario_aware=True, feedback_mode='full', collapse_defense_state=False`** (line 22): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees. Contains explicit raise statements; see source for exception types and conditions.
- **`state_keyself, state`** (line 64): Convert a simulation state or a 4-tuple into the table key.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees. Contains explicit raise statements; see source for exception types and conditions.
- **`select_actionself, state, available_actions, training=True`** (line 90): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees. Contains explicit raise statements; see source for exception types and conditions.
- **`get_q_valuesself, state, available_actions`** (line 123): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`updateself, state, action, reward, next_state, next_available_actions, done`** (line 131): Apply one Q-learning update for the transition actually taken.  For terminal transitions (``done=True``) the target is the reward alone. For non-terminal transitions it is ``reward + gamma * max_a' Q(next_state, a')``.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`decay_epsilonself`** (line 166): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`saveself, path`** (line 173): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: Contains filesystem/output write calls; inspect this function's call sites before invoking it.
- **`loadself, path`** (line 191): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees. Contains explicit raise statements; see source for exception types and conditions.

## Top-level functions

No top-level functions are declared.
## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
