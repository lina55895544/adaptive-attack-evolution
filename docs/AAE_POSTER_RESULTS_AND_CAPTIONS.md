# AAE Poster Results and Captions

## Verified result scope

The adaptive-replanning comparison is the saved experiment `aae_v3_r2_adaptive_replanning_v1`: scenario `a_strong_b_weak`, V3_R2 topology, Sensor C off, five seeds (7, 42, 99, 123, 2026), 40 attempts per seed and policy. Each arm therefore has 200 attempts. The Q-learning arms used the existing seed-specific training tables; the experiment did not retrain them. Source: [`experiment_manifest.json`](../outputs/experiments_aae_adaptive_replanning_v1/experiment_manifest.json) and [`comparison_summary.csv`](../outputs/experiments_aae_adaptive_replanning_v1/comparison_summary.csv).

| Policy arm | Successes / attempts | Success rate | Mean reward / attempt | Mean decisions / attempt | Blocked transitions |
|---|---:|---:|---:|---:|---:|
| Original Q-learning | 200 / 200 | 100% | 13.805 | 4.415 | 3 |
| Adaptive replanning, full feedback | 200 / 200 | 100% | 14.195 | 5.845 | 18 |
| Adaptive rule-only (Q frozen) | 200 / 200 | 100% | 14.205 | 5.835 | 18 |
| Feedback-ablation adaptive arm | 200 / 200 | 100% | 10.000 | 5.590 | 78 |
| Random | 136 / 200 | 68% | 9.515 | 7.585 | 77 |
| Fixed | 200 / 200 | 100% | 10.335 | 6.555 | 111 |

The table is attempt-weighted across equally sized seed strata. These are descriptive outcomes for one synthetic scenario and topology. Success is at ceiling for five arms, so this result does not distinguish their success performance. More blocks in one arm are not a direct measure of policy quality by themselves; they are evidence of different attempted transitions under the recorded policy and defense draws.

For the adaptive full-feedback arm, per-seed blocked transitions are 0, 1, 0, 15, and 2 respectively (18 total). It completed 200/200 attempts. In the seed-123, attempt-1 trace, the agent attempted `file_server → internal_server`, was blocked, stayed at `file_server`, updated the attempted Q value from 3.429807750367398 to 3.631826975292074, and then selected `file_server → database` under `temporary_block_avoidance`. That attempt reached the target with five decisions, one blocked transition, and total reward +7.

### What the comparison shows

Under these fixed settings, the saved full-feedback adaptive arm records actual Q updates and route replanning. In the selected seed-123 trace, the post-block action is explained by the planner's temporary exclusion of the blocked edge because an unblocked path remained. The Q value changed, but the event evidence does not say that this Q update made the new edge the unique greedy preference. The comparison's full and rule-only arms have almost identical aggregate outcomes, and both are at a 100% success ceiling. This experiment therefore supports an execution and observability claim, not a causal claim that Q learning improves the result.

The feedback-ablation arm changes both state/reward feedback and the separate block-avoidance setting. It is not a single-factor causal ablation. Random is the only arm below the 100% ceiling here, at 136/200. Fixed reaches 200/200 despite 111 blocked transitions, illustrating why success, blocks, decision count, and reward should be shown as separate measures.

### Historical results stay separate

Older `outputs/experiments/`, `outputs/experiments_v3_r2/`, LOSO, and extended-run results belong to different evaluation questions, training tables, or protocols. Do not add their denominators to the adaptive experiment or describe them as one pooled performance estimate. The seed-123 attempt is a new adaptive-replanning experiment; historical attack evolution remains historical evidence.

## Figure captions

1. **Figure 1 — Implemented AAE adaptive cycle.** A conceptual summary of the event-driven code path: an edge is attempted, the synthetic defense responds, the agent records and updates from the response, and the adaptive planner scores a new continuation. The attempt repeats until a modeled terminal condition. The arrows summarize the implementation and are not an experimental trace. Sources: [`src/session.py`](../src/session.py), [`src/simulation_environment.py`](../src/simulation_environment.py), [`src/adaptive_replanner.py`](../src/adaptive_replanner.py).
2. **Figure 2 — V3_R2 directed topology.** Nodes and directed edges are drawn from the versioned graph returned by `build_network("aae_v3_r2")`. Sensor labels identify guarded destination nodes. Sensor C is present on Database in this topology but disabled for the cited experiment. Source: [`src/network_model.py`](../src/network_model.py); experiment config in the adaptive run folder.
3. **Figure 3 — Saved seed-123 attempt 1.** The actual allowed path was attacker → internet → mail server → file server → database. A separate dashed branch shows the blocked attempt from file server to internal server; the agent remained at file server. It then chose the direct database continuation. Event IDs `:23`, `:25`, `:27`, `:29`, `:30`, and `:36` document action, defense, update, replan, next action, and terminal outcome. The route change cause recorded for event `:29` is `temporary_block_avoidance`.
4. **Figure 4 — Q update after the seed-123 block.** The attempted `file_server → internal_server` value changed from 3.4298 to 3.6318 after reward −5. The nonterminal bootstrap target was 5.4500 (γ=.95, future Q≈11.0000; α=.1). The updated value rose because the previous value was below that target. This Q change is distinct from the planner's edge-avoidance cause.
5. **Figure 5 — Policy outcome summary.** Database reach and blocked transition counts from five seeds and 40 attempts per policy on `a_strong_b_weak`, topology V3_R2, Sensor C off. Each bar annotates successes/200 and total blocks. Five arms reached the success ceiling; Random reached 136/200. No confidence interval or significance test is implied.
6. **Figure 6 — Success by saved seed.** Per-seed success rates, 40 attempts per policy/seed. This shows seed-level outcomes and makes the fixed/random variation visible. The five-seed sample is descriptive; it does not estimate a confidence interval or establish out-of-sample performance.

## Suggested poster narrative

AAE implements a synthetic feedback loop in which a tabular Q-learning policy acts on a versioned directed graph with probabilistic defensive sensors. An adaptive variant scores simple paths from current Q values and replans after each recorded response; observed blocked edges are temporarily avoided when another route remains. In a saved seed-123 example, a blocked transition left the agent at its source, generated an immediate Q update, and was followed by a route change attributed to block avoidance; the attempt then reached the database. Across five seeds and 200 attempts per arm in one scenario, adaptive, original-Q, rule-only, ablation, and fixed arms all reached the database on 100% of attempts, while Random reached 68%. The success-rate ceiling and the ablation design limit causal interpretation. These results verify the prototype's recorded behavior under the stated simulation conditions; they do not establish general superiority or real-network performance.

## Suggested layout

- Left column: Figure 1 (cycle) above Figure 2 (topology).
- Center: Figure 3 trace and Figure 4 Q update as the event-level evidence.
- Right column: Figure 5 as the headline comparison and Figure 6 as the per-seed view, beside the limitations paragraph.

For a compact poster, prioritize Figures 1, 2, 3, 5, and 6; include Figure 4 when the methods space can explain why a negative reward can still yield a positive Q delta.

## Reproducible figure exports

The independent PNG (320 DPI) and SVG exports are in [`poster_assets/figures/`](../poster_assets/figures/). Curated source extracts are in [`poster_assets/data/`](../poster_assets/data/). Regenerate the same collection with `python scripts/generate_poster_assets.py`; this reads the saved CSV, event JSON, and topology source and does not run experiments.
