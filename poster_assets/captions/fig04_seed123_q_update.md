# Figure 4 — Recorded Q update after a block

**Caption.** For the attempted transition from `file_server` to `internal_server`, Q changed from 3.4298 to 3.6318 after reward −5. The nonterminal TD target was 5.4500 because future Q was approximately 11.0000. Since the old Q was below the target, the update increased its value.

**Provenance:** same seed/scenario/arm/attempt as Figure 3; `q_updated` event `attack-a_strong_b_weak-seed123:27`. Formula uses α=.1 and γ=.95 as stored in that event. This update does not establish that the action became preferred or caused the route change; the following replan records `temporary_block_avoidance`.
