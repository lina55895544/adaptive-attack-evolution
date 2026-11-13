# Figure 1 — Implemented AAE adaptive cycle

**Caption.** An attempted edge produces a synthetic defense response. The session records outcome and position, computes a reward and (when enabled) updates the selected Q value. The adaptive policy then scores legal simple routes and executes one next edge. This loop ends at the modeled target, dead end, or decision limit.

**Provenance:** conceptual diagram from `src/session.py`, `src/simulation_environment.py`, `src/q_learning_agent.py`, and `src/adaptive_replanner.py`. Not a run, event sequence, or causal result. No seed, attempt, or event IDs apply.
