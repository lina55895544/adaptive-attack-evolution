# `tests/test_live_run_timeline_handoff.py`

[Open source file](../../tests/test_live_run_timeline_handoff.py)

## Declared purpose

The live Simulation source is a temporary, event-exact Timeline source.

## Imports and dependencies

- `src.baseline_policy`
- `src.session`
- `webui.replay_state`
- `webui.runs`
- `webui.sources`
- `webui.timeline_graph`
- `webui.viewer`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `_partial_live_view` (line 12)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_live_snapshot_contains_only_real_recorded_events_and_is_in_progresstmp_path` (line 28)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_live_handoff_resolves_exact_attempt_and_event_without_replaying` (line 49)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
