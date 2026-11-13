# `src/session.py`

[Open source file](../../src/session.py)

## Declared purpose

Run repeated simulation attempts and record every event.

This module is the single place where an attempt is executed. Attack evolution
(``src.attack_evolution``) and the dashboard's live runs both call
``run_session``, so they cannot drift apart.

A session is a sequence of independent attempts. Each attempt starts a new
``SimulationEnvironment`` (new defense seed). A ``QLearningAgent`` keeps its
Q-table across attempts, and it is updated after every transition when
``learn=True``. Any other policy only has ``select_action(state, actions)``
and is never updated.

Recorded events
---------------
* ``attempt_start``: an attempt begins at the attacker node.
* ``decision``: one transition. Holds the state key, the Q-values before the
  decision, the chosen action, the defense outcome, the reward, the Q-value
  after the update and whether the transition terminated the attempt.
* ``attempt_end``: the terminal state of the attempt.

Events carry ``run_id`` and a session-wide ``event_index``. No wall-clock time
is recorded: ordering comes from ``event_index``.

## Imports and dependencies

- `dataclasses`
- `src.adaptive_replanner`
- `src.network_model`
- `src.q_learning_agent`
- `src.rewards`
- `src.scenarios`
- `src.simulation_environment`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

### `class SessionResult` (line 41)

No docstring is declared for this symbol. See its source for the complete implementation.

- **`max_decisionsself`** (line 53): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
### `class SessionStream` (line 78)

Run a session one recorded event at a time.

``next_event()`` advances the engine by exactly one event and returns it.
``run_all()`` consumes the rest and returns the ``SessionResult``. Both
paths execute the same code, so a stepped run and a batch run record the
same events.

- **`__init__self, policy, scenario_name, attempts, seed, max_steps=10, learn=False, run_id='session', policy_name=None, topology_id=TOPOLOGY_V1, max_decisions=None, sensor_c_enabled=False, sensor_c_detect_prob=0.5, sensor_c_block_prob=0.2, adaptive_replanning=False, avoid_blocked_edges=True`** (line 87): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees. Contains explicit raise statements; see source for exception types and conditions.
- **`next_eventself`** (line 146): Advance the engine by one event. Returns None when the run is finished.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees. Contains try/except/finally handling; see source for caught exception types.
- **`run_allself`** (line 156): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`_runself`** (line 161): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Top-level functions

### `_state_dictkey` (line 57)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_greedyq_values` (line 67)

Return (greedy_action, is_tie). greedy_action is None when tied.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `run_sessionpolicy, scenario_name, attempts, seed, max_steps=10, learn=False, run_id='session', policy_name=None, topology_id=TOPOLOGY_V1, max_decisions=None, sensor_c_enabled=False, sensor_c_detect_prob=0.5, sensor_c_block_prob=0.2, adaptive_replanning=False, avoid_blocked_edges=True` (line 678)

Run ``attempts`` independent attempts and return a ``SessionResult``.

``learn`` is honoured only for a ``QLearningAgent``. The agent is updated
in place, so pass a copy if the caller must keep the original table.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
