# Leave-one-scenario-out evaluation

Status: measured on the current code. The model and the earlier results are unchanged.
Reproduce with `python -m src.loso --seeds 42 123 2026` (about 20 seconds). Outputs are in
`outputs/loso/`.

## Question

Does a Q-learning policy learned on two training scenarios transfer to the third?
Three distinct questions are kept apart:

| Question | Protocol | Status |
|---|---|---|
| Generalization to a held-out *training* scenario | Leave-one-scenario-out (this document) | Measured |
| Online adaptation (learning while playing the scenario) | `online_adaptation` in `src/loso.py` | Measured, separate |
| Completely unseen scenarios | Held-out test scenarios with the table trained on all three training scenarios (`outputs/experiments`) | Measured earlier, not re-run here |

## Protocol and leakage controls

For each held-out training scenario H and each training seed S in {42, 123, 2026}:

1. **Training uses two scenarios only.** `train_agent(..., scenarios=<two names>)` (`src/training.py`).
   The new argument accepts only `TRAIN_SCENARIOS` names and raises `ValueError` otherwise, so
   a held-out test scenario cannot enter. The default behaviour (no `scenarios` argument) is
   unchanged.
2. **Every fold starts from an empty table.** `train_agent` creates a new `QLearningAgent` and
   never loads a file (`src/training.py`, agent creation). A test writes a stale table with
   held-out keys into the output folder and confirms it is not read.
3. **Tables are saved, then reloaded for evaluation** (`outputs/loso/<H>/seed_<S>/<variant>/q_table.json`).
   Evaluation builds a fresh agent from that file, so the evaluated policy is exactly the saved one.
4. **Evaluation is on H only**, with environment seed `S + i` for episode `i`. Every policy sees the
   same defense draws. Per-episode outcomes match `src.evaluate_agent.evaluate_policy` exactly
   (tested for the Q-learning and Random policies).
5. **Random** uses seed S, as in `src.evaluate_agent`.

Training uses 1000 episodes per fold (500 per training scenario). Evaluation uses 1000 episodes
per policy.

## Two variants

- **Scenario-aware:** the key contains the scenario name. Its two-scenario table has no entries
  for H, so on H it is expected to behave like Random. The results confirm this.
- **Scenario-agnostic:** one table shared by the training scenarios, with no scenario in the key.
  This is the only variant that can carry a route preference to H.

## Results

Success rate in percent, mean ± standard deviation over the three training seeds. Per-seed values in brackets.

### Route-sensitive held-out scenarios

| Held-out | Policy | Success (per seed) |
|---|---|---|
| a_strong_b_weak | Q-learning, scenario-aware | 86.97 ± 0.40 [87.40, 86.90, 86.60] |
| a_strong_b_weak | Q-learning, scenario-agnostic | **76.93 ± 0.91** [77.90, 76.80, 76.10] |
| a_strong_b_weak | Random | 86.97 ± 0.40 [87.40, 86.90, 86.60] |
| a_strong_b_weak | Always internal_server (also "Fixed") | 76.93 ± 0.91 |
| a_strong_b_weak | Always server_b (diagnostic) | 97.67 ± 0.40 |
| b_strong_a_weak | Q-learning, scenario-aware | 87.40 ± 0.78 [87.00, 88.30, 86.90] |
| b_strong_a_weak | Q-learning, scenario-agnostic | **76.93 ± 0.91** [77.90, 76.80, 76.10] |
| b_strong_a_weak | Random | 87.40 ± 0.78 [87.00, 88.30, 86.90] |
| b_strong_a_weak | Always internal_server (also "Fixed") | 97.67 ± 0.40 |
| b_strong_a_weak | Always server_b (diagnostic) | 76.93 ± 0.91 |

Paired difference, scenario-agnostic minus Random (percentage points, standard error over episodes):

| Held-out | Seed 42 | Seed 123 | Seed 2026 |
|---|---|---|---|
| a_strong_b_weak | −9.5 ± 0.93 | −10.1 ± 0.95 | −10.5 ± 0.97 |
| b_strong_a_weak | −9.1 ± 0.91 | −11.5 ± 1.01 | −10.8 ± 0.98 |

Scenario-aware minus Random is exactly 0 in every fold and seed.

### Route-invariant held-out scenario (no route claim)

| Held-out | Policy | Success |
|---|---|---|
| balanced | every policy, including Random, Fixed and both always-routes | 89.63 ± 1.17 [90.50, 90.10, 88.30] |

Both sensors are identical (0.5, 0.2), so the route cannot change the outcome. All paired
differences are exactly 0.

### Learned route preference

The scenario-agnostic table, read at the `web_server` decision:

| Held-out | Preferred route (all seeds) | Better route for H (diagnostic) |
|---|---|---|
| a_strong_b_weak | internal_server (9.90 vs 5.33 at seed 42) | server_b (97.7 vs 76.9) |
| b_strong_a_weak | server_b (9.92 vs 8.26 at seed 42) | internal_server (97.7 vs 76.9) |

The preference is wrong on both route-sensitive folds in all three seeds.

### Online adaptation (separate question)

Starting from an empty scenario-aware table and learning while playing (200 attempts, learning on).
Share of `server_b` choices at `web_server`, first half vs second half:

| Scenario | Seed 42 | Seed 123 | Seed 2026 |
|---|---|---|---|
| a_strong_b_weak (server_b is better) | 96 → 100 | 99 → 100 | 99 → 100 |
| b_strong_a_weak (internal_server is better) | 98 → 100 (**wrong route locked in**) | 0 → 0 (correct) | 0 → 0 (correct) |

## Interpretation

- **Generalization to a held-out training scenario: not shown.** The scenario-aware table is Random
  by construction. The scenario-agnostic table is 9 to 11.5 points worse than Random on both
  route-sensitive folds, in every seed. Its paired standard errors are about 1 point, so the gap is
  well outside the episode noise. It is not a small or inconclusive difference.
- **Why the agnostic result is so consistent, and what it does not show.** Each fold keeps only one
  route-sensitive scenario in training. The fold that holds out `a_strong_b_weak` trains on
  `b_strong_a_weak`, whose better route is `internal_server`, so the table learns `internal_server`.
  The fold that holds out `b_strong_a_weak` trains on `a_strong_b_weak`, whose better route is
  `server_b`, so the table learns `server_b`. In both folds the held-out scenario prefers the
  opposite route. The test therefore measures transfer from the opposite route, not transfer in
  general. Treat it as a diagnostic of this three-scenario design, not as a general verdict on the
  learner.
- **Route-invariant scenario:** the balanced fold cannot separate any policies, so it makes no
  claim about route choice.
- **Online adaptation is not generalization.** With learning on, the agent reaches the better
  route in five of six route-sensitive runs. In one run (b_strong_a_weak, seed 42) it converged to the
  worse route and stayed there for 200 attempts. Online learning can lock in a wrong preference.
- **Unseen scenarios.** The four held-out test scenarios in `outputs/experiments` use tables trained
  on all three training scenarios. They are a different test from LOSO and are not re-run here.

## Limitations

1. Only three training scenarios. In each of the two route-sensitive folds there is one
   route-sensitive training scenario, and it is the opposite of the held-out one. A stronger test needs more route-sensitive training
   scenarios in both orientations. Adding them would mean new scenario definitions, which need team
   approval.
2. Three training seeds. The standard deviations are over seeds, not over scenario definitions.
3. The evaluation uses one fixed set of 1000 episodes per fold and seed. No confidence intervals
   are computed beyond the paired standard error.
4. The protocol changes no model parameters. A better learner might transfer where this one does
   not. That would be a new result, not a fix to this one.
5. The scenario-aware variant cannot transfer by design. Its held-out score is not a measure of the
   learner.

## Recommended next steps (not done here)

- Report the scenario-aware LOSO result as a by-design null, as in `docs/q_learning_agent.md`.
- Present the agnostic LOSO result as evidence that this design does not transfer, with the
  opposite-route mechanism stated.
- To test transfer properly, propose extra route-sensitive training scenarios in both orientations
  and get team approval before defining them.
- Keep online adaptation separate, and report how often it locks in the worse route.

## Files

- `src/loso.py`: protocol, paired comparisons, online adaptation, summary, CLI.
- `src/training.py`: `scenarios` argument (new, default unchanged).
- `tests/test_loso_protocol.py`: 13 tests (fold construction, leakage, reproducibility, equality with `evaluate_policy`).
- `outputs/loso/results.csv`, `paired_differences.csv`, `summary.csv`, `online_adaptation.csv`, and per-fold tables.
