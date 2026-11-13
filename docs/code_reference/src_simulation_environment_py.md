# `src/simulation_environment.py`

[Open source file](../../src/simulation_environment.py)

## Declared purpose

No docstring is declared for this symbol. See its source for the complete implementation.

## Imports and dependencies

- `dataclasses`
- `src.network_model`
- `src.scenarios`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

### `class SimulationState` (line 8)

No docstring is declared for this symbol. See its source for the complete implementation.

No methods declared.
### `class SimulationEnvironment` (line 21)

Directed-network simulator. Blocks reject an edge without ending an attempt.

- **`__init__self, max_steps=10, scenario_name='balanced', seed=None, topology_id=TOPOLOGY_V1, max_decisions=None, sensor_c_enabled=False, sensor_c_detect_prob=0.5, sensor_c_block_prob=0.2`** (line 24): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees. Contains explicit raise statements; see source for exception types and conditions.
- **`resetself`** (line 48): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`available_actionsself`** (line 59): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees. Contains explicit raise statements; see source for exception types and conditions.
- **`stepself, next_node`** (line 66): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees. Contains explicit raise statements; see source for exception types and conditions.
- **`_terminateself, reason`** (line 114): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`terminateself, reason`** (line 118): Safely terminate an active attempt for a simulator-level reason.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees. Contains explicit raise statements; see source for exception types and conditions.

## Top-level functions

No top-level functions are declared.
## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
