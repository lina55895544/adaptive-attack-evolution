# `src/trace.py`

[Open source file](../../src/trace.py)

## Declared purpose

Step-by-step traces of a single simulated episode.

Used by the dashboard's Simulation Explorer and by tests. The function calls
the real environment, defense model, reward function and policy, so the
trace is exactly what the engine produced. It never updates a Q-table.

## Imports and dependencies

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

### `run_traced_episodepolicy, scenario_name, seed, max_steps=10` (line 13)

Run one episode and return its per-step trace.

``policy`` is either a ``QLearningAgent`` (used greedily, no update) or any
object with ``select_action(state, actions)``. The result is a dict with
``steps`` (one dict per attempted transition), ``final_node``,
``terminal_reason``, ``status`` and ``total_reward``.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- Contains explicit raise statements; see source for exception types and conditions.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
