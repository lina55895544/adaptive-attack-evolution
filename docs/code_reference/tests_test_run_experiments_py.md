# `tests/test_run_experiments.py`

[Open source file](../../tests/test_run_experiments.py)

## Declared purpose

The experiment pipeline writes the expected layout and a valid manifest.

## Imports and dependencies

- `csv`
- `hashlib`
- `importlib`
- `json`
- `pytest`
- `src.run_experiments`
- `sys`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

No top-level classes are declared.

## Top-level functions

### `tiny_runtmp_path_factory` (line 15)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_expected_files_existtiny_run` (line 28)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_manifest_hashes_match_filestiny_run` (line 48)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains file read/open calls.

### `test_v2_experiment_emits_ordered_phase_eventstiny_run` (line 60)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains file read/open calls.

### `test_evaluation_has_held_out_and_control_rowstiny_run` (line 81)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `test_same_seed_reproduces_training_tabletmp_path` (line 103)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains file read/open calls.

### `test_importing_modules_does_not_run_experimentstmp_path, monkeypatch` (line 114)

Importing a script must not write outputs or start a run.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
