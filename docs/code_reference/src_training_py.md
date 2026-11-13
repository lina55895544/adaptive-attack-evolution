# `src/training.py`

[Open source file](../../src/training.py)

## Declared purpose

No docstring is declared for this symbol. See its source for the complete implementation.

## Imports and dependencies

- `argparse`
- `csv`
- `json`
- `pathlib`
- `src.network_model`
- `src.provenance`
- `src.q_learning_agent`
- `src.rewards`
- `src.scenarios`
- `src.simulation_environment`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `train_agentepisodes=100, max_steps=10, seed=42, output_dir='outputs', scenario_name='all', scenario_aware=True, scenarios=None, topology_id=TOPOLOGY_V1, max_decisions=None, sensor_c_enabled=False, sensor_c_detect_prob=0.5, sensor_c_block_prob=0.2, feedback_mode='full', progress_callback=None` (line 30)

Train a Q-learning agent over the training scenarios.

Episodes cycle through the selected training scenarios in order. Each
episode gets its own environment seeded with ``seed + episode``, while
the agent's Q-table persists across all episodes.

With ``scenario_aware=False`` the scenario is removed from the state key,
so all training scenarios share one set of Q-values.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.
- Contains explicit raise statements; see source for exception types and conditions.

### `mainargv=None` (line 402)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
