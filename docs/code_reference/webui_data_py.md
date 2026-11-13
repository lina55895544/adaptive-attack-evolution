# `webui/data.py`

[Open source file](../../webui/data.py)

## Declared purpose

Load and validate experiment outputs for the dashboard.

This module has no Streamlit dependency, so it can be unit-tested directly.
Every loader returns a ``Loaded`` object whose ``status`` says whether the data
is usable. Callers must show the status and message instead of substituting
values when something is missing, empty, malformed or incompatible.

## Imports and dependencies

- `dataclasses`
- `json`
- `pandas`
- `pathlib`
- `re`
- `src.attack_evolution`
- `src.provenance`
- `src.q_learning_agent`
- `src.training`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

### `class Loaded` (line 75)

Result of reading one output file.

- **`okself`** (line 84): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Top-level functions

### `load_csvpath, required=()` (line 88)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains file read/open calls.
- Contains try/except/finally handling; see source for caught exception types.

### `load_json_listpath` (line 116)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- Contains try/except/finally handling; see source for caught exception types.

### `load_json_dictpath` (line 136)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- Contains try/except/finally handling; see source for caught exception types.

### `load_q_tablepath, scenario_aware=True` (line 153)

Load a Q-table into a DataFrame, one row per (state, action).

Legacy tables without the scenario field are reported as ``incompatible``
with the reason, never silently converted.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- Contains try/except/finally handling; see source for caught exception types.

### `discover_seed_dirsroot` (line 192)

Return [(seed, path)] for ``seed_<n>`` folders under root, sorted by seed.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `read_manifestseed_dir` (line 207)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `attack_scenariosseed_dir` (line 211)

Scenario folders available under attack_evolution/ for one seed.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `load_attack_runseed_dir, scenario` (line 219)

Load attempt_log, attempt_summary and evolved table for one scenario.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- Contains try/except/finally handling; see source for caught exception types.

### `load_training_runseed_dir, variant` (line 264)

variant: 'training_scenario_aware' or 'training_scenario_agnostic'.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- Contains try/except/finally handling; see source for caught exception types.

### `load_evaluationseed_dir, variant='evaluation_held_out'` (line 299)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `nodes_from_transitionsrows` (line 309)

Walk allowed transitions from the attacker node.

``rows`` is an iterable of dicts with from_node, to_node and
transition_allowed (bool or 'True'/'False'). Returns the visited nodes and
the node a BLOCKED transition was attempted into (or None).

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `outcome_tableoutcomes` (line 329)

Counts and percentages for the three defense outcomes (zeros included).

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `aggregate_across_seedsframes_by_seed` (line 344)

Mean and standard deviation of each metric over seeds.

``frames_by_seed`` maps seed -> evaluation DataFrame. Returns a frame with
one row per (scenario, policy), or an empty frame if there is no input.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
