# `src/audit_scenario_keys.py`

[Open source file](../../src/audit_scenario_keys.py)

## Declared purpose

Audit the scenario-aware Q-table on held-out scenarios.

For each scenario this script replays the same evaluation episodes that
``src.evaluate_agent.evaluate_policy`` uses (environment seed = seed + episode),
with the greedy Q-learning policy and with the Random baseline. For every
decision it records:

* whether the state key is present in the loaded table,
* the Q-values of the available actions,
* whether all of them are zero,
* whether the maximum is tied.

It also checks whether the two policies make identical choices in every episode,
which is the condition for identical scores.

Usage:
    python -m src.audit_scenario_keys
Writes outputs/audits/scenario_key_audit/ (decisions.csv, summary.csv, report.txt).

## Imports and dependencies

- `argparse`
- `collections`
- `csv`
- `json`
- `pathlib`
- `src.baseline_policy`
- `src.q_learning_agent`
- `src.simulation_environment`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `_episodepolicy, scenario, episode_number, max_steps, record=None, table=None` (line 38)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `audittable_path=DEFAULT_TABLE, scenarios=None, episodes=1000, seed=42, max_steps=10` (line 70)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_writepath, rows` (line 112)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.

### `mainargv=None` (line 122)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
