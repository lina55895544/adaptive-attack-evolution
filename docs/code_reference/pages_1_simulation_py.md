# `pages/1_Simulation.py`

[Open source file](../../pages/1_Simulation.py)

## Declared purpose

Simulation: watch the real engine play attempts, or replay a recorded run.

Pressing Start creates a live stream from ``src.session``. The engine computes one
event at a time as the viewer asks for it. Playback of a saved run reads its
recorded events and never recomputes them.

## Imports and dependencies

- `datetime`
- `json`
- `pathlib`
- `src.baseline_policy`
- `src.network_model`
- `src.provenance`
- `src.q_learning_agent`
- `src.scenarios`
- `src.session`
- `src.training`
- `streamlit`
- `sys`
- `uuid`
- `webui`
- `webui.runs`
- `webui.scenario_info`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `trained_tablestopology_id, sensor_c_enabled=False, sensor_c_detect_prob=0.5, sensor_c_block_prob=0.2, feedback_mode='full'` (line 37)

Compatible trained tables: label -> (path, scenario_aware).

**Static side-effect/error scan:**
- Contains file read/open calls.
- Contains try/except/finally handling; see source for caught exception types.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
