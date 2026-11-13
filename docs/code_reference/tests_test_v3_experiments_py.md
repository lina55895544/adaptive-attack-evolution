# `tests/test_v3_experiments.py`

[Open source file](../../tests/test_v3_experiments.py)

## Declared purpose

No docstring is declared for this symbol. See its source for the complete implementation.

## Imports and dependencies

- `pathlib`
- `src.defense_model`
- `src.network_model`
- `src.provenance`
- `src.q_learning_agent`
- `src.rewards`
- `src.simulation_environment`
- `tempfile`
- `unittest`
- `webui.network_map`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

### `class TestV3Conditions` (line 16)

No docstring is declared for this symbol. See its source for the complete implementation.

- **`test_sensor_c_disabled_is_inert_and_enabled_parameters_applyself`** (line 17): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_feedback_ablation_masks_defense_state_and_rewardself`** (line 47): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_block_update_can_change_next_choice_without_forced_switchself`** (line 60): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`test_q_metadata_rejects_topology_and_sensor_mismatchself`** (line 73): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: Contains filesystem/output write calls; inspect this function's call sites before invoking it.
- **`test_v3_map_renders_every_model_edge_and_marks_blocked_target_unenteredself`** (line 85): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Top-level functions

No top-level functions are declared.
## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
