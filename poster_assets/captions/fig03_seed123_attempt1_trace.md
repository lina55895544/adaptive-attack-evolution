# Figure 3 — Saved seed-123 attempt 1

**Caption.** The agent traversed attacker → internet → mail server → file server. It attempted `file_server → internal_server`, received `BLOCKED`, and remained at `file_server`. Replanning selected the allowed direct continuation to Database; the attempt ended successfully after five decisions.

**Provenance:** `outputs/experiments_aae_adaptive_replanning_v1/seed_123/a_strong_b_weak/adaptive_replanning_full/events.json`; seed 123, scenario `a_strong_b_weak`, policy arm `adaptive_replanning_full`, attempt 1. Event IDs end in `:23` (action), `:25` (block), `:27` (Q update), `:29` (replan), `:30` (next action), and `:36` (terminal). The planner records `temporary_block_avoidance`; this route change is rule-driven. Single stochastic example.
