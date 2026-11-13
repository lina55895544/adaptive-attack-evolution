# `tests/test_timeline_actual_source.py`

[Open source file](../../tests/test_timeline_actual_source.py)

## Declared purpose

Regression checks against an existing, read-only versioned experiment log.

## Imports and dependencies

- `json`
- `pathlib`
- `pytest`
- `webui.sources`
- `webui.timeline_graph`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `test_v3_r2_saved_trace_preserves_real_decisions_rewards_and_block_revisit` (line 11)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_timeline_component_uses_a_fresh_frontend_schema_name` (line 54)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains file read/open calls.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
