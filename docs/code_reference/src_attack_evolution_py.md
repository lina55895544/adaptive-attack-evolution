# `src/attack_evolution.py`

[Open source file](../../src/attack_evolution.py)

## Declared purpose

Repeated-attempt attack evolution in the isolated simulation.

Terminology
-----------
* Attempt: one independent simulation episode with a new environment
  (new defense seed). It starts at the attacker node and ends when the
  simulation terminates (blocked, database reached, dead end or max steps).
* Decision: one action chosen by the agent inside an attempt.
* Persistent learning: the Q-table, which is carried from one attempt to the
  next and saved at the end of the run.

Closed loop, per decision
-------------------------
1. The agent builds the state key from the live simulation state, the same
   key the training run used (see ``QLearningAgent.state_key``).
2. It greedily selects an action from its Q-values (no exploration).
3. The simulation executes the transition and the defense decides its outcome.
4. The reward is computed by ``src.rewards.transition_reward``.
5. The Q-value of the chosen action in that state is updated. If the
   transition was BLOCKED, the attempt is terminal, so the update uses
   target = reward (no bootstrapping).
6. The next attempt starts from a fresh environment and, because the Q-table
   was updated, its decision at the same state uses the new values.

``prior_feedback`` in the log records the outcome of the previous attempt's
transition taken from the same decision state. It is recorded for analysis
and is not a separate input to the policy: the feedback reaches the policy
only through the updated Q-values.

Set ``learn=False`` to replay the trained policy without any update.

## Imports and dependencies

- `argparse`
- `csv`
- `hashlib`
- `json`
- `pathlib`
- `src.network_model`
- `src.provenance`
- `src.q_learning_agent`
- `src.scenarios`
- `src.session`
- `src.timeline`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `_file_sha256path` (line 100)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `decision_recordevent` (line 108)

Map a recorded decision event to a row of attempt_log.csv.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `run_attack_evolutionscenario_name='a_strong_b_weak', attempts=10, seed=42, q_table_path=DEFAULT_Q_TABLE, output_dir=DEFAULT_OUTPUT_DIR, max_steps=10, learn=True, scenario_aware=True, alpha=DEFAULT_ALPHA, gamma=DEFAULT_GAMMA, topology_id=TOPOLOGY_V1, max_decisions=None, sensor_c_enabled=False, sensor_c_detect_prob=0.5, sensor_c_block_prob=0.2, feedback_mode='full', adaptive_replanning=False, avoid_blocked_edges=True` (line 141)

Run repeated attempts against one scenario and write the logs.

The attempts are executed by ``src.session.run_session``. This function
only validates inputs, writes files and maps events to the CSV layout.
The source Q-table is only read. The updated table is written to
``output_dir/q_table_evolved.json``.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.
- Contains explicit raise statements; see source for exception types and conditions.

### `mainargv=None` (line 312)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
