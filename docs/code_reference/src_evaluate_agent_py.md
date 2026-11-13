# `src/evaluate_agent.py`

[Open source file](../../src/evaluate_agent.py)

## Declared purpose

No docstring is declared for this symbol. See its source for the complete implementation.

## Imports and dependencies

- `argparse`
- `csv`
- `pathlib`
- `src.baseline_policy`
- `src.metrics`
- `src.network_model`
- `src.provenance`
- `src.q_learning_agent`
- `src.rewards`
- `src.simulation_environment`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `run_episodeenvironment, policy, episode_number` (line 26)

Run one evaluation episode.

The policy is only queried for actions. The Q-learning agent is called
with ``training=False`` and never updated, so evaluation leaves the
Q-table untouched.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `evaluate_policypolicy, scenario_name, episodes=100, seed=42, max_steps=10, topology_id=TOPOLOGY_V1, max_decisions=None, sensor_c_enabled=False, sensor_c_detect_prob=0.5, sensor_c_block_prob=0.2` (line 88)

Evaluate one policy over ``episodes`` simulation episodes.

Episode ``i`` uses environment seed ``seed + i`` for every policy, so
different policies face the same sequence of defense outcomes as long
as they take the same actions.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- Contains explicit raise statements; see source for exception types and conditions.

### `_make_policiesq_table_path, agnostic_q_table_path, seed, feedback_mode='full', topology_id=TOPOLOGY_V1` (line 135)

Build fresh policy objects so no policy state leaks between runs.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `run_full_evaluationq_table_path=DEFAULT_Q_TABLE, output_dir=DEFAULT_OUTPUT_DIR, episodes=100, seed=42, agnostic_q_table_path=None, max_steps=10, scenarios=None, topology_id=TOPOLOGY_V1, max_decisions=None, sensor_c_enabled=False, sensor_c_detect_prob=0.5, sensor_c_block_prob=0.2, feedback_mode='full', ablation_q_table_path=None` (line 156)

Compare Q-learning with the baselines on the held-out test scenarios.

``q_table_path`` is the scenario-aware table. ``agnostic_q_table_path``
is an optional table trained with ``scenario_aware=False``. ``scenarios``
defaults to ``TEST_SCENARIOS``; pass training scenario names to run an
in-distribution control.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.
- Contains explicit raise statements; see source for exception types and conditions.

### `mainargv=None` (line 276)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
