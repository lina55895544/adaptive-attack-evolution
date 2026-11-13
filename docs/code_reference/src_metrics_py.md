# `src/metrics.py`

[Open source file](../../src/metrics.py)

## Declared purpose

No docstring is declared for this symbol. See its source for the complete implementation.

## Imports and dependencies

- No imports.

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `calculate_metricsepisode_results, event_records` (line 2)

Calculate performance metrics for simulation episodes.

Units:
- success_rate: percent of episodes whose final node is the database.
- average_reward: mean total reward per episode (reward units).
- average_steps / average_decisions: mean attempted actions per attempt.
- detection_count: number of transitions (events) with ``detected``
  True, counting both DETECTED and BLOCKED outcomes. This is a count
  of events, not of episodes.
- blocked_termination_rate: compatibility metric; percentage terminating
  specifically because of BLOCKED (normally zero in the continuing model).

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.
- Contains explicit raise statements; see source for exception types and conditions.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
