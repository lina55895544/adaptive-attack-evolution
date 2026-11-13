# Poster Figure Catalog and Provenance

All generated charts/diagrams have standalone 320-DPI PNG and SVG exports in `figures/`. Each caption below includes provenance. The evidence extracts in `data/` are curated copies; original experiment results remain under `outputs/experiments_aae_adaptive_replanning_v1/` and were not modified. `scripts/generate_poster_assets.py` regenerates the figures and evidence extracts from those saved files.

## Recommended poster set

Use **Figures 1, 2, 3, 5, and 6** for a balanced poster: method, topology, event-level example, aggregate comparison, and seed-level spread. Add Figure 4 when there is room to explain the Q-update arithmetic. Figures 1–2 are conceptual/structural, while Figures 3–6 use actual saved result records.

## Figure inventory

| Figure | Files | Evidence type | Recommended use |
|---|---|---|---|
| 1. Implemented adaptive cycle | [`fig01_adaptive_cycle.png`](figures/fig01_adaptive_cycle.png), [`SVG`](figures/fig01_adaptive_cycle.svg), [caption](captions/fig01_adaptive_cycle.md) | Conceptual summary of code | Method overview |
| 2. V3_R2 directed topology | [`fig02_v3_r2_topology.png`](figures/fig02_v3_r2_topology.png), [`SVG`](figures/fig02_v3_r2_topology.svg), [caption](captions/fig02_v3_r2_topology.md) | Actual graph source | Simulation setup |
| 3. Seed-123 attempt 1 trace | [`fig03_seed123_attempt1_trace.png`](figures/fig03_seed123_attempt1_trace.png), [`SVG`](figures/fig03_seed123_attempt1_trace.svg), [caption](captions/fig03_seed123_attempt1_trace.md) | Actual events: `:23`, `:25`, `:27`, `:29`, `:30`, `:36` | Key adaptation evidence |
| 4. Seed-123 Q update | [`fig04_seed123_q_update.png`](figures/fig04_seed123_q_update.png), [`SVG`](figures/fig04_seed123_q_update.svg), [caption](captions/fig04_seed123_q_update.md) | Actual Q event `:27` | Explain the learning update |
| 5. Success and blocks by policy | [`fig05_policy_success_and_blocks.png`](figures/fig05_policy_success_and_blocks.png), [`SVG`](figures/fig05_policy_success_and_blocks.svg), [caption](captions/fig05_policy_success_and_blocks.md) | Five seeds × 40 attempts × six arms | Aggregate outcome comparison |
| 6. Success by seed | [`fig06_success_by_seed.png`](figures/fig06_success_by_seed.png), [`SVG`](figures/fig06_success_by_seed.svg), [caption](captions/fig06_success_by_seed.md) | Same saved comparison, per-seed rows | Show the ceiling and seed structure |

## Source and calculation register

### Figure 1

- **Demonstrates:** the implemented event-driven adaptive loop.
- **Source:** `src/session.py`, `src/simulation_environment.py`, `src/adaptive_replanner.py`.
- **Seed/scenario/policy/attempt:** not applicable; this is a conceptual diagram.
- **Calculation:** hand-laid workflow blocks and arrows matching the source control flow.
- **Limit:** not an event-derived trace, experimental outcome, or evidence of causal effect.

### Figure 2

- **Demonstrates:** nodes, directed edges, sensor locations, and target in V3_R2.
- **Source:** `src/network_model.py`; run configuration `outputs/experiments_aae_adaptive_replanning_v1/seed_123/a_strong_b_weak/adaptive_replanning_full/run_config.json`.
- **Seed/scenario/policy/attempt:** cited run uses seed 123, `a_strong_b_weak`, `adaptive_replanning_full`; topology is invariant across runs; no particular attempt.
- **Calculation:** graph built from `build_network(TOPOLOGY_V3_R2)`; positions are only a diagram layout. No edges were inferred from results.
- **Limit:** diagram layout does not encode probability or relative ease. Sensor C exists on Database but was disabled in the experiment.

### Figure 3

- **Demonstrates:** the actual attempt's allowed path, blocked attempted edge, unchanged position, and replanned continuation.
- **Source experiment:** `outputs/experiments_aae_adaptive_replanning_v1/seed_123/a_strong_b_weak/adaptive_replanning_full/events.json`.
- **Seed/scenario/policy/attempt:** 123 / `a_strong_b_weak` / `adaptive_replanning_full` / 1.
- **Event IDs:** `attack-a_strong_b_weak-seed123:23` action, `:25` defense response, `:27` Q update, `:29` route replan, `:30` selected continuation, `:36` attempt termination.
- **Calculation:** successful transitions form the actual path; the `BLOCKED` attempted edge is drawn as a separate dashed branch, not as an entered node; the replan label uses `route_change_cause=temporary_block_avoidance`.
- **Limit:** one stochastic trace; not representative of the full run by itself.

### Figure 4

- **Demonstrates:** the recorded Q before, TD target, and Q after for the blocked edge.
- **Source experiment:** same seed-123 folder as Figure 3; event ID `attack-a_strong_b_weak-seed123:27`.
- **Seed/scenario/policy/attempt:** 123 / `a_strong_b_weak` / `adaptive_replanning_full` / 1.
- **Values:** Q before 3.429807750367398; reward −5; future Q 10.999999999593854; target 5.44999999961416; Q after 3.631826975292074.
- **Calculation:** target = reward + γ × future Q; Q after = Q before + α × (target − Q before), α=.1 and γ=.95. Values taken from `q_updated` event, rounded to four decimal places in figure.
- **Limit:** the positive change does not mean the blocked action became preferable. The planner attributes the next route choice to temporary block avoidance.

### Figure 5

- **Demonstrates:** aggregate database reach and block counts for the six comparison arms.
- **Source experiment:** `outputs/experiments_aae_adaptive_replanning_v1/comparison_summary.csv`; detailed configs/events under `seed_<seed>/a_strong_b_weak/<arm>/`.
- **Seeds and denominators:** 7, 42, 99, 123, 2026; 40 attempts per seed/arm; 200 attempts per arm.
- **Calculation:** sum `successes`, `attempts`, `blocked_transitions` across the five seed rows. Success rate is pooled successes divided by pooled attempts; all seed strata have equal n.
- **Limit:** one scenario, one topology, Sensor C off. Five of six policies reached 100%; this ceiling prevents discriminating success rates. No intervals or significance tests are shown.

### Figure 6

- **Demonstrates:** the seed-level success matrix for the same six arms.
- **Source experiment:** same `comparison_summary.csv` as Figure 5.
- **Seed/scenario/policy/attempt:** five stated seeds; `a_strong_b_weak`; each displayed cell has 40 attempts.
- **Calculation:** saved `success_rate` per seed/policy, displayed as a percentage.
- **Limit:** five seeds and one scenario are descriptive only. This is not an uncertainty interval or a generalization test.

## Data files

- [`adaptive_comparison_summary.csv`](data/adaptive_comparison_summary.csv): a curated copy of the 30 saved seed/policy summary rows.
- [`adaptive_comparison_by_policy.csv`](data/adaptive_comparison_by_policy.csv): attempt-weighted aggregates and source denominators derived from those rows.
- [`seed123_attempt1_event_evidence.json`](data/seed123_attempt1_event_evidence.json): relevant recorded events from the selected trace, preserving event IDs and original fields.

## Screenshots

Genuine app screenshots, when captured, are listed under `screenshots/` with their own captions and source details. They must be captured from the Streamlit interface using the recorded seed-123 data; no screenshots are fabricated or reconstructed for this catalog.
