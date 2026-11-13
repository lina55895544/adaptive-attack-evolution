# AAE Algorithm and Research Explanation

This document explains the implemented simulator and the saved adaptive-replanning experiment. It is intended as a methods reference for a poster, presentation, and oral defense. All claims below are bounded by the finite, synthetic graph and recorded experiment design.

## 1. Research problem

AAE studies a narrow question in an isolated graph simulator: when a route-selection policy receives explicit outcomes from synthetic defensive sensors, how do its tabular values and subsequent route decisions change? A defender's response is useful to the model because it distinguishes an allowed, undetected move from an allowed-but-detected move and from a rejected transition. Those outcomes produce different state signals and rewards. The adaptive arm additionally treats an observed block as local route information and replans within the current attempt.

The system does not model real credentials, exploitation, network protocols, or operational actions. It does not establish that a simulated route policy would behave the same way in a real network.

## 2. Proposed adaptive cycle

The implementation's loop is **ATTACK → DEFENSE RESPONSE → OBSERVE → ANALYZE → LEARN → STRATEGY EVOLVES → NEW ATTACK PATH → REPEAT**. Each step is a code-level operation, not a claim that the agent has human-like understanding.

| Stage | What is computed | Main implementation |
|---|---|---|
| Attack | Choose one legal outgoing node and attempt the edge. | `src/session.py` (`run_session`, `SessionStream`); `src/adaptive_replanner.py` for adaptive route choice. |
| Defense response | Find the destination sensor, sample detection and conditional blocking. | `src/simulation_environment.py::step`; `src/defense_model.py::DefenseModel.decide`; `src/scenarios.py`. |
| Observe | Record outcome, whether movement was allowed, new simulated position, reward, and prior feedback. | Session event generator; event types `defense_responded` and `feedback_observed`. |
| Analyze | Build the next state and available action set. If blocked, retain position; record the edge as blocked for this attempt. | `SimulationEnvironment.step`; `AdaptiveReplanner.observe_block`; `src/timeline.py`. |
| Learn | Update the value for the state/action just attempted, unless learning is off. | `src/q_learning_agent.py::QLearningAgent.update`; `src/rewards.py::transition_reward`. |
| Strategy evolves | Re-score simple paths using current Q values and apply temporary block avoidance. | `src/adaptive_replanner.py::AdaptiveReplanner.plan`; replan metadata written by `src/attack_evolution.py` / session. |
| New attack path | Execute the first edge of the current best continuation, then wait for the next observed response. | Adaptive session path in `src/attack_evolution.py` / `src/session.py`. |
| Repeat | Continue until database reached, dead end, or decision cap; reset temporary edge blocks at the next attempt. | `src/simulation_environment.py`, `src/adaptive_replanner.py::reset_attempt`. |

```mermaid
flowchart LR
  A[Attempt edge] --> D[Defense samples response]
  D --> O[Observe outcome and position]
  O --> Q[Reward and Q update]
  Q --> P[Adaptive path scoring]
  P --> N[Execute next edge]
  N --> D
  D --> T{Terminal?}
  T -->|No| O
  T -->|Yes| E[Record attempt result]
  E --> R[Next attempt retains learned Q table]
```

## 3. Mathematical model

### State and action

The Q table key is `((scenario, node, defense_mode, progress_steps), action)`. `scenario` is the literal scenario label when scenario-aware and `*` when scenario-agnostic. `node` is the agent's current simulated node. `defense_mode` is a boolean that becomes true after a detected outcome and stays true for the rest of that attempt. `progress_steps` counts allowed edge traversals; a blocked attempt increments `decision_count` but does not advance position or progress. The action is a destination node among the current graph successors.

The state therefore includes the synthetic scenario configuration and observed detection history, but does not encode the full event history or which individual sensors were previously encountered. The feedback-ablation mode collapses the persistent detection bit to false. It does not disable physical defense effects.

### Q table and selection

The table is a Python dictionary keyed by state/action pair. Missing entries read as `0.0`. During training, `select_action(..., training=True)` chooses a uniformly random available action with probability `epsilon`; otherwise it chooses uniformly among maximum-Q actions. Defaults: `alpha=0.1`, `gamma=0.95`, `epsilon=1.0`, `epsilon_min=0.05`, `epsilon_decay=0.995`. `training.py` decays epsilon by multiplying by `0.995` once per episode, with a floor of `0.05`.

For attack-evolution and ordinary live greedy runs, epsilon exploration is not used. Tied greedy actions still use the agent's seeded random generator. The adaptive planner differs from single-step greedy selection: it scores whole candidate routes using current action values, then takes only the first edge. The original Q-learning arm is the comparison without that separate path planner.

### Reward and update

For full feedback, reward terms are:

| Response | Allowed? | Base reward | Additional database bonus |
|---|---:|---:|---:|
| `NOT_DETECTED` | Yes | +1 | +10 if this allowed move enters database |
| `DETECTED` | Yes | −1 | +10 if this allowed move enters database |
| `BLOCKED` | No | −5 | 0; the destination was not entered |

For `feedback_ablation`, the base outcome reward is set to zero; an allowed move into database still receives the +10 target bonus. This is the implemented ablation and should be described exactly this way.

The agent computes:

\[
Q_{t+1}(s,a)=Q_t(s,a)+\alpha\left[r+\gamma\max_{a'\in A(s')}Q_t(s',a')-Q_t(s,a)\right]
\]

If the transition is terminal or `next_available_actions` is empty, the future term is zero and the target is `r`. Here `A(s')` is the available action set returned by the environment/session, not every graph node. An attempted blocked edge is normally nonterminal: current position remains at the source, so the agent can try another outgoing edge. If a block happens on the decision limit, the attempt ends at the cap and the update is terminal.

### Attempt boundaries and persistence

An attempt begins with `SimulationEnvironment.reset()`. Position, progress, decision count, the defense's attempt state, and the planner's temporary blocked-edge counts reset. Q values do not reset between attempts of a single `run_session`; learning therefore persists across attempts. Attack-evolution experiment arms load a pre-existing table, update a separate in-memory table during the run where learning is on, then serialize the evolved table to that arm's own folder. A frozen rule-only arm does not update Q. Original Q learning remains available without a replanner.

## 4. Adaptive replanning

`AdaptiveReplanner.plan(state)` is called at attempt start and after observed feedback in the adaptive loop. It finds simple directed routes from the current node to `database` with `networkx.all_simple_paths`; simple paths contain no repeated node. If the current node is already the target, a graph/node is invalid, or no route exists, planning returns no plan.

For a route `v_0, v_1, ..., v_n`, route score is:

\[
S(route)=\sum_{i=0}^{n-1}\gamma^i Q((scenario,v_i,defense\_mode,progress\_steps+i),v_{i+1})
\]

This is an implemented heuristic. Q values already reflect downstream estimates, so their sum can double count downstream value; it must not be presented as an unbiased expected return. When there is an exact maximum-score tie, sorted routes are passed through the agent's seeded random choice.

An observed block increments a count for that directed edge for the current attempt. If block avoidance is enabled and at least one database path contains no observed blocked edge, paths that do contain a blocked edge are excluded. If every current path contains a previously blocked edge, the planner falls back to all paths and subtracts 5 score points per previous block on that route. A finite `max_decisions` bounds retries. If there is no route or no legal next action, the run terminates according to the environment/session terminal logic. At the next attempt, the temporary block counts are cleared.

The planner emits metadata about route candidates, selected score, unrestricted Q-best route, avoided edges, fallback, tie breaks, trigger, and `route_change_cause`. The session executes only the selected route's next edge, then replans after the response. A new route can be selected because of a changed Q score, a temporary block exclusion, a retry penalty, or a planning tie. These causes must not be conflated.

## 5. Worked example: saved seed 123, attempt 1

### Source and starting plan

Source: `outputs/experiments_aae_adaptive_replanning_v1/seed_123/a_strong_b_weak/adaptive_replanning_full/`. The config states 40 attempts, seed 123, topology `aae_v3_r2`, full feedback, learning on, scenario-aware Q values, `alpha=0.1`, `gamma=0.95`, max 10 decisions, and Sensor C disabled. The experiment reuses existing `outputs/experiments_v3_r2/sensor_c_off/seed_123` training tables; it did not retrain them.

The first plan at event ID `attack-a_strong_b_weak-seed123:1` is:

`attacker → internet → mail_server → file_server → internal_server → database`

At decision 1, `attacker → internet` is undetected, allowed, reward +1. The initial route is executed one edge at a time. At decision 2, `internet → mail_server` is `DETECTED` but allowed, reward −1. The persistent detection state changes, but movement continues. At decision 3, `mail_server → file_server` is `NOT_DETECTED`, allowed, reward +1.

### Block and Q update

At decision 4, the selected edge is `file_server → internal_server`. Sensor B returns `BLOCKED`; transition is denied and the current node remains `file_server`. Reward is −5. Relevant event IDs: defense response `:25`, Q update `:27`.

The event logs show:

| Quantity | Recorded value |
|---|---:|
| Q before for `(a_strong_b_weak, file_server, false, 3) → internal_server` | 3.429807750367398 |
| Reward | −5 |
| Future Q at the retained source state | 10.999999999593854 |
| Target, `−5 + 0.95 × future Q` | 5.44999999961416 |
| Updated Q, with α = 0.1 | 3.631826975292074 |
| Difference | +0.202019224924676 |

The Q value increased because its old value (about 3.43) was below the TD target (about 5.45), despite the negative immediate reward. A negative reward does not guarantee a negative Q delta when the bootstrapped target is still larger than the previous Q value.

### Replanning and outcome

Event `:29` records the replanning trigger `defense_feedback`, avoided edge `file_server → internal_server`, and cause `temporary_block_avoidance`. The alternate route `file_server → database` is selected. Event `:30` records the next action. This immediate route choice is directly attributable to the block-avoidance rule in the planner; it is **not** evidence that the Q update made `database` the preferred action over `internal_server`. The block avoidance excluded that edge for this attempt while an unblocked path existed.

At decision 5, `file_server → database` is allowed and undetected, reward +11 (+1 outcome +10 target). Event `:36` records `reached_database`; the attempt summary has five decisions, four allowed progress steps, one blocked transition, total reward +7, and success. The reward total is `+1 −1 +1 −5 +11 = +7`. This single trace demonstrates that the engine preserved position, logged feedback and updated Q, replanned and continued to the target; it is not a population-level performance result.

## 6. What this implementation contributes

The prototype brings together: a defensive simulator that produces recorded feedback; a tabular state/action value function; attempt-persistent learning; a within-attempt, Q-scored replanner; observed-block avoidance and bounded retry fallback; route-level and event-level evidence; a synchronized live Simulation and Timeline selection; historical event reconstruction; and baseline experiment arms. These are implementation properties, not claims of global novelty, real-world effectiveness, or superiority.

## 7. Limitations and scientific honesty

### Q-driven changes and rule-driven avoidance

The planner uses Q scores, but the seed-123 example's immediate route change was caused by a temporary block exclusion. A logged Q update is not automatically a strategy change. If the updated Q value is not the unique maximum, the greedy action can remain unchanged. Conversely, a route can change because a tie was broken differently or because the set of eligible routes changed. The event's cause metadata and action/value evidence should be read together.

### Feedback ablation

The feedback-ablation arm collapses the persistent detection state and removes the base outcome reward, while physical sensor blocks remain active and the database bonus remains. In the current runner it also does not apply the separate blocked-edge avoidance rule. This changes more than one feedback channel; it is not a clean single-factor causal ablation. Interpret it as a comparison of the implemented arm settings, not proof that any single feedback component caused a measured outcome.

### Scenario keys and out-of-distribution evaluation

Scenario-aware state keys use literal scenario names. A held-out scenario without matching Q entries therefore falls back to zero-valued/tied actions; apparent zero-shot transfer is not provided by this representation. Scenario-agnostic keys share values, but the LOSO audit reports underperformance versus Random on route-sensitive folds. OOD conclusions require respecting these key-compatibility effects and the separately documented LOSO protocol in [`docs/loso_evaluation.md`](loso_evaluation.md).

### Success-rate ceiling and experimental scope

The saved adaptive comparison contains five seeds × 40 attempts = 200 attempts per arm, one scenario (`a_strong_b_weak`), one topology (`aae_v3_r2`), and one Sensor C-off condition. All Q-learning, adaptive, rule-only, feedback-ablation, and fixed arms succeeded on 200/200 attempts; Random succeeded on 136/200 (68%). Thus success rate is at ceiling for most arms and cannot discriminate among them. Block counts, reward, decision counts, and route-event evidence distinguish observed behavior but are not interchangeable outcome metrics. The experiment is descriptive and limited; it does not show a general advantage of adaptive replanning.

Historical experiments use different experiment versions, training conditions, scenarios, and sometimes topologies. They should not be pooled with this adaptive comparison into a single performance claim. The saved evidence demonstrates that the coded cycle can execute, record and replay behavior under specified synthetic conditions. It does not establish causal superiority, safety against real attackers, defender effectiveness in production, or generalization to unseen networks.

## 8. Poster-ready research text

**Problem statement.** This prototype studies how a route-selection agent responds to synthetic detection and blocking feedback in a finite, directed network simulation.

**Approach.** A tabular Q-learning policy receives outcome-dependent rewards. An adaptive variant scores simple routes with current Q values, replans after observed transitions, and temporarily avoids blocked edges when another path to the database remains.

**Methodology.** We evaluated six policy arms on the `aae_v3_r2` topology in scenario `a_strong_b_weak`, with Sensor C disabled. Five saved seeds contributed 40 attempts per arm (200 total per arm). Q-learning arms reused existing seed-specific training tables; no retraining was performed for this comparison.

**Prototype contribution.** The platform links simulation events to replayable network maps, Q-update inspection, route analysis, and seed-level experiment dashboards.

**Experimental finding.** Each adaptive full-feedback run recorded blocked edges followed by replanning when blocks occurred; across five seeds the arm recorded 18 blocked transitions and 200/200 database successes. The original Q arm also achieved 200/200 successes with three blocked transitions. Random achieved 136/200 successes, while Fixed achieved 200/200. The high success ceiling among several arms limits performance comparison.

**Limitations.** Results come from a small synthetic topology and one scenario. Immediate route changes may result from explicit block avoidance rather than a changed Q preference. The implemented feedback ablation changes multiple feedback mechanisms, and the current results do not establish causality or out-of-distribution generalization.

**Conclusion.** The saved trace verifies an end-to-end implementation of defensive feedback, Q updates, within-attempt replanning, and event replay. Broader comparative or real-world conclusions require additional controlled evaluation.
