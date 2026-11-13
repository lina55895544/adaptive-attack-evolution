# `src/provenance.py`

[Open source file](../../src/provenance.py)

## Declared purpose

Q-table experiment provenance helpers used to prevent cross-condition reuse.

## Imports and dependencies

- `hashlib`
- `json`
- `pathlib`
- `src.network_model`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `_digestpath` (line 10)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `write_q_metadataq_table_path, *, topology_id, sensor_c_enabled=False, sensor_c_detect_prob=None, sensor_c_block_prob=None, feedback_mode='full', experiment_version=None` (line 18)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.

### `validate_q_metadataq_table_path, *, topology_id, sensor_c_enabled=False, sensor_c_detect_prob=None, sensor_c_block_prob=None, feedback_mode='full', require_metadata=False` (line 42)

Raise ValueError if a table's recorded experiment condition differs.

**Static side-effect/error scan:**
- Contains file read/open calls.
- Contains explicit raise statements; see source for exception types and conditions.
- Contains try/except/finally handling; see source for caught exception types.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
