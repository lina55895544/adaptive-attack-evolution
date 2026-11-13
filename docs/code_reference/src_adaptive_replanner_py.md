# `src/adaptive_replanner.py`

[Open source file](../../src/adaptive_replanner.py)

## Declared purpose

Feedback-driven, receding-horizon route planning for simulated AAE runs.

Candidate routes are simple directed paths from the current node to Database.
Each is ranked by a discounted sum of the trained Q-values along that route.
This sum is a planning heuristic, not a calibrated return estimate, because
the Q-values already include downstream value.

An edge blocked in the current attempt is temporarily avoided whenever at
least one simple Database route remains without any such edge. If every
remaining route uses a blocked edge, routes are re-enabled and receive a
penalty of 5 points per prior block on that route. The environment's decision
limit bounds retries. Only observed blocks affect this rule.

## Imports and dependencies

- `dataclasses`
- `networkx`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

### `class RoutePlan` (line 25)

No docstring is declared for this symbol. See its source for the complete implementation.

- **`avoidance_activeself`** (line 36): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
### `class AdaptiveReplanner` (line 40)

Rank legal simple continuations using Q-values and observed blocks.

- **`__init__self, agent, graph, target='database', avoid_blocked_edges=True`** (line 43): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`reset_attemptself`** (line 50): Clear temporary block avoidance at the start of each attempt.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`observe_blockself, from_node, to_node`** (line 54): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`planself, state`** (line 58): Return the best currently supported simple route, or ``None``.  The planner considers only observed topology and the agent's current Q-table. Hypothetical future states hold the current observed defense bit constant and advance progress by one for each route edge.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`_route_q_scoreself, route, state`** (line 141): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Top-level functions

No top-level functions are declared.
## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
