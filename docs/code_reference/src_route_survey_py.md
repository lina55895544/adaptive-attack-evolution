# `src/route_survey.py`

[Open source file](../../src/route_survey.py)

## Declared purpose

Survey route changes across saved tables, seeds and scenarios.

For each saved trained table (seeds x scenario-aware/agnostic) and each
scenario, run one greedy session with learning on, then classify the strategy
changes with ``src.strategy.analyse_strategy``. The output records what the
policy actually did; nothing is forced.

Usage:
    python -m src.route_survey --attempts 200
Writes outputs/experiments/extended_runs/route_change_survey/
    summary.csv           one row per table x scenario
    strategy_changes.csv  one row per recorded strategy change

## Imports and dependencies

- `argparse`
- `collections`
- `csv`
- `pathlib`
- `src.network_model`
- `src.provenance`
- `src.q_learning_agent`
- `src.scenarios`
- `src.session`
- `src.strategy`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `surveyattempts=200, seeds=SEEDS, scenarios=SCENARIOS, experiments_root=None, topology_id=TOPOLOGY_V1, sensor_c_enabled=False, sensor_c_detect_prob=0.5, sensor_c_block_prob=0.2` (line 38)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- Contains explicit raise statements; see source for exception types and conditions.

### `_writepath, rows` (line 118)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.

### `mainargv=None` (line 128)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
