# `src/loso.py`

[Open source file](../../src/loso.py)

## Declared purpose

Leave-one-scenario-out (LOSO) evaluation over the three training scenarios.

Protocol, per held-out training scenario H and per training seed S:

1. Training uses only the other two training scenarios (``train_agent`` with an
   explicit ``scenarios`` list). Each fold starts from an empty Q-table. Nothing
   is loaded from an earlier run.
2. The trained table is saved to ``<output>/H/seed_S/<variant>/q_table.json``.
   Evaluation loads that file into a fresh agent, so the evaluated policy is the
   saved one and carries no state from training.
3. Every policy is evaluated on H only. Episode ``i`` uses environment seed
   ``S + i`` for every policy, so policies face the same defense draws.
4. The Random baseline uses seed S, as in ``src.evaluate_agent``.

What each row means
-------------------
* ``Q-learning (scenario-aware)``: the table has entries only for the two
  training scenarios. It cannot have learned values for H, so on H it is
  expected to behave like Random.
* ``Q-learning (scenario-agnostic)``: one table shared by all training
  scenarios, with no scenario in the key. This is the only variant that can
  transfer a learned route preference to H.

Two concepts are kept apart:

* Generalization to a held-out *training* scenario: this protocol (LOSO).
* Online adaptation: the agent learns while playing H from an empty table.
  See ``run_online_adaptation``. It is not generalization.

Route-invariant scenarios (both sensors identical) cannot differ in outcome
by route choice, so they are reported separately and carry no route claim.

Usage:
    python -m src.loso --seeds 42 123 2026

## Imports and dependencies

- `argparse`
- `csv`
- `json`
- `math`
- `pathlib`
- `src.baseline_policy`
- `src.q_learning_agent`
- `src.scenarios`
- `src.session`
- `src.trace`
- `src.training`
- `statistics`

## First-party importers

- No direct first-party importer detected by module import scan.

## Related tests (name/import scan)

- No test file mentions this filename; this is not evidence of untested behavior.

## Classes and methods

### `class AlwaysRoute` (line 65)

Diagnostic policy: always takes one named route when it is available.

- **`__init__self, route`** (line 68): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.
- **`select_actionself, state, available_actions`** (line 71): No docstring is declared for this symbol. See its source for the complete implementation.
  - Static side-effect/error scan: No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Top-level functions

### `folds` (line 75)

(held_out, training_list) for each training scenario.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `route_invariantname` (line 81)

True when the two sensors are identical, so the route cannot change outcomes.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_load_agentpath, aware, seed` (line 88)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `evaluate_episodespolicy, scenario, seed, episodes, max_steps=10` (line 95)

Per-episode outcomes. Same environment seeds (seed + i) for every policy.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_summarizerows` (line 112)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_paired_differencerows_a, rows_b` (line 126)

Mean per-episode difference in success (a minus b) and its standard error.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `run_foldheld, train_list, seed, output_dir, train_episodes=1000, eval_episodes=1000, max_steps=10` (line 135)

Train on ``train_list`` only, save tables, evaluate on ``held``.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `run_lososeeds=DEFAULT_SEEDS, output_dir=DEFAULT_OUTPUT, train_episodes=1000, eval_episodes=1000, max_steps=10` (line 186)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `_writepath, rows` (line 211)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- Contains filesystem/output write calls; inspect this function's call sites before invoking it.

### `online_adaptationscenario, seed, attempts=200, max_steps=10` (line 222)

Learning while playing the scenario from an empty table. Not generalization.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `summarizeresults` (line 245)

Mean and standard deviation of success over training seeds, per fold and policy.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

### `mainargv=None` (line 268)

No docstring is declared for this symbol. See its source for the complete implementation.

**Static side-effect/error scan:**
- No filesystem or UI write call was detected by this static scan; runtime effects may still come from callees.

## Data and control notes

This inventory reflects declared Python syntax and docstrings. Function return shapes, exception guarantees, call order, and runtime side effects must be confirmed in the linked source; the static scan intentionally does not infer behavior that is not stated in code.
