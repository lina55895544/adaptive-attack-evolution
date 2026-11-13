# `src/run_experiments.py`

[Open source file](../../src/run_experiments.py)

## Declared purpose

Run the full experiment pipeline for one or more seeds.

For each seed this script writes, under ``<output-dir>/seed_<seed>/``:

* ``training_scenario_aware/``      Q-table and logs, scenario-aware state keys
* ``training_scenario_agnostic/``   Q-table and logs, shared state keys
* ``attack_evolution/<scenario>/``  repeated attempts using the scenario-aware table
* ``evaluation_held_out/``          Q-learning (both tables), Random, Fixed on held-out scenarios
* ``evaluation_in_distribution/``   the same policies on the training scenarios (control)
* ``evaluation_held_out/plots/``    bar charts of the held-out comparison
* ``attack_evolution/<scenario>/*.png``  route, Q-value and outcome charts
* ``manifest.json``                 configuration, file list and SHA-256 hashes

Usage:
    python -m src.run_experiments --seeds 42 123 2026

## Imports and dependencies

- `argparse`
- `datetime`
- `hashlib`
- `json`
- `networkx`
- `pathlib`
- `platform`
- `src.attack_evolution`
- `src.evaluate_agent`
- `src.network_model`
- `src.plot_attack_evolution`
- `src.plot_evaluation`
- `src.scenarios`
- `src.training`
- `sys`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `_sha256path` (line 43)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `run_seedseed, output_root, episodes=1000, eval_episodes=1000, attack_attempts=50, max_steps=10, topology_id=TOPOLOGY_V2, sensor_c_enabled=False, sensor_c_detect_prob=0.5, sensor_c_block_prob=0.2` (line 51)

Run every experiment for one seed and write its manifest.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.
- Contains explicit raise statements; see source for exception types and conditions.

### `mainargv=None` (line 218)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
