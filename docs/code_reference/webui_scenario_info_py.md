# `webui/scenario_info.py`

[Open source file](../../webui/scenario_info.py)

## Declared purpose

Scenario descriptions derived from the real scenario definitions.

Nothing here changes a scenario. Every value comes from ``src.scenarios``.

* ``split``: "training" for scenarios in ``TRAIN_SCENARIOS``, "held-out" for
  ``TEST_SCENARIOS``. Held-out means not used for training in the current
  experiments. It does not mean the scenario is unseen by any future run.
* ``route_sensitive``: the two sensors differ, so the route can change the
  outcome. ``route_invariant`` is the opposite case (identical sensors).
* ``expected_route``: the route whose guarding sensor has the lower configured
  block probability, P(detected) x P(blocked | detected). This is a property of
  the configuration only. It is not a learned result. None if the sensors tie.

## Imports and dependencies

- `src.network_model`
- `src.scenarios`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `_blockedprofile` (line 21)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `scenario_profilename, topology_id='aae_v1'` (line 25)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- Contains explicit raise statements; see source for exception types and conditions.

### `describe_profileprofile` (line 74)

Short, factual sentences for a scenario profile.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
