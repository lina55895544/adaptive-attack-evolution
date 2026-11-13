# AAE Complete Codebase Guide

This guide describes the implementation in this checkout, including the adaptive-replanning prototype and its Streamlit review interface. The simulator is a local, synthetic graph model; its transitions do not connect to real infrastructure. Paths are repository-relative and link to source.

## Contents

- [Purpose and boundaries](#purpose-and-boundaries)
- [Repository map](#repository-map)
- [Architecture and data flow](#architecture-and-data-flow)
- [Simulation and learning contracts](#simulation-and-learning-contracts)
- [Adaptive planner](#adaptive-planner)
- [Events, replay, and result processing](#events-replay-and-result-processing)
- [Worked API examples](#worked-api-examples)
- [File-by-file reference](#file-by-file-reference)
- [Configuration, generated files, and tests](#configuration-generated-files-and-tests)
- [Related guides](#related-guides)

## Purpose and boundaries

AAE compares a simulated route-selecting agent with synthetic defensive sensors on a versioned directed graph. The main loop is: choose one legal outgoing edge, let the environment sample a defense outcome, retain or advance the simulated position, assign a reward, optionally update a Q-table, record an event, and (for the adaptive policy) plan the next simple path to the target. Experiments and UI views consume those same engine records.

The platform separates live computation, saved event replays, historical experiment output, conceptual explanations, and hand-authored illustrations with labels. A replay moves through recorded events; it does not rerun the model. The application is not an operational scanner, exploit framework, or connector to a real network.

## Repository map

Maintained first-party files are linked below. Generated run data and caches are described in [Configuration, generated files, and tests](#configuration-generated-files-and-tests), rather than copied into this source map.

| Area | Files |
|---|---|
| Entrypoints | [`app.py`](../app.py), [`README.md`](../README.md), [`requirements.txt`](../requirements.txt) |
| Streamlit pages | [`pages/0_Overview.py`](../pages/0_Overview.py), [`pages/1_Simulation.py`](../pages/1_Simulation.py), [`pages/3_Timeline_Analysis.py`](../pages/3_Timeline_Analysis.py), [`pages/4_Real_Results.py`](../pages/4_Real_Results.py), [`pages/5_Method_Limitations.py`](../pages/5_Method_Limitations.py) |
| Engine | [`src/network_model.py`](../src/network_model.py), [`src/scenarios.py`](../src/scenarios.py), [`src/defense_model.py`](../src/defense_model.py), [`src/simulation_environment.py`](../src/simulation_environment.py), [`src/rewards.py`](../src/rewards.py), [`src/q_learning_agent.py`](../src/q_learning_agent.py), [`src/adaptive_replanner.py`](../src/adaptive_replanner.py), [`src/baseline_policy.py`](../src/baseline_policy.py), [`src/session.py`](../src/session.py), [`src/strategy.py`](../src/strategy.py), [`src/trace.py`](../src/trace.py), [`src/timeline.py`](../src/timeline.py), [`src/provenance.py`](../src/provenance.py) |
| Research workflows | [`src/training.py`](../src/training.py), [`src/evaluate_agent.py`](../src/evaluate_agent.py), [`src/metrics.py`](../src/metrics.py), [`src/attack_evolution.py`](../src/attack_evolution.py), [`src/run_experiments.py`](../src/run_experiments.py), [`src/run_adaptive_replanning_experiment.py`](../src/run_adaptive_replanning_experiment.py), [`src/route_survey.py`](../src/route_survey.py), [`src/loso.py`](../src/loso.py), [`src/audit_scenario_keys.py`](../src/audit_scenario_keys.py), [`src/compare_training_scenarios.py`](../src/compare_training_scenarios.py), [`src/check_q_values.py`](../src/check_q_values.py) |
| Plot scripts | [`src/plot_attack_evolution.py`](../src/plot_attack_evolution.py), [`src/plot_attack_timeline.py`](../src/plot_attack_timeline.py), [`src/plot_evaluation.py`](../src/plot_evaluation.py), [`src/plot_unseen_results.py`](../src/plot_unseen_results.py) |
| UI shared components | [`webui/theme.py`](../webui/theme.py), [`webui/tokens.py`](../webui/tokens.py), [`webui/overview.py`](../webui/overview.py), [`webui/scenario_info.py`](../webui/scenario_info.py), [`webui/q_lab.py`](../webui/q_lab.py), [`webui/diagrams.py`](../webui/diagrams.py), [`webui/walkthrough.py`](../webui/walkthrough.py), [`webui/charts.py`](../webui/charts.py) |
| UI data, replay, and visualization | [`webui/data.py`](../webui/data.py), [`webui/sources.py`](../webui/sources.py), [`webui/runs.py`](../webui/runs.py), [`webui/viewer.py`](../webui/viewer.py), [`webui/replay.py`](../webui/replay.py), [`webui/replay_state.py`](../webui/replay_state.py), [`webui/replay_inspector.py`](../webui/replay_inspector.py), [`webui/network_map.py`](../webui/network_map.py), [`webui/network_replay.py`](../webui/network_replay.py), [`webui/timeline_graph.py`](../webui/timeline_graph.py), [`webui/timeline_helpers.py`](../webui/timeline_helpers.py), [`webui/analysis.py`](../webui/analysis.py), [`webui/research_dashboard.py`](../webui/research_dashboard.py) |
| UI assets | [`assets/logo.svg`](../assets/logo.svg), [`assets/logo-light.svg`](../assets/logo-light.svg), [`webui/logo.svg`](../webui/logo.svg), [`webui/components/ambient.js`](../webui/components/ambient.js), [`webui/components/network/index.html`](../webui/components/network/index.html), [`webui/components/timeline/index.html`](../webui/components/timeline/index.html) |
| Existing technical documentation | [`docs/project_scope.md`](project_scope.md), [`docs/network_design.md`](network_design.md), [`docs/defense_model.md`](defense_model.md), [`docs/rl_environment.md`](rl_environment.md), [`docs/q_learning_agent.md`](q_learning_agent.md), [`docs/interface.md`](interface.md), [`docs/loso_evaluation.md`](loso_evaluation.md) |
| Tests | [`tests/`](../tests/) contains the focused module, experiment, source-integrity, UI contract, and replay tests catalogued below. |

The supplementary [module and test index](code_reference/MODULE_INDEX.md) lists the maintained Python files, top-level functions/classes, declared dependencies, and test modules in detail. It is generated from Python AST metadata so the names reflect the checked-out source.

## Architecture and data flow

### Dependency architecture

```mermaid
flowchart TD
  UI[app.py and pages/] --> UIX[webui components]
  UIX --> EV[src.session and src.timeline]
  UIX --> DATA[webui.data and webui.sources]
  EV --> ENV[src.simulation_environment]
  EV --> AGENT[src.q_learning_agent]
  EV --> PLAN[src.adaptive_replanner]
  ENV --> GRAPH[src.network_model]
  ENV --> DEF[src.scenarios and src.defense_model]
  EV --> REWARD[src.rewards]
  EXP[src.training / evaluation / attack_evolution] --> EV
  EXP --> RESULT[CSV, JSON, plots, manifests]
  DATA --> RESULT
```

### End-to-end simulation

```mermaid
sequenceDiagram
  participant Runner as SessionStream / run_session
  participant Policy as Q policy or baseline
  participant Planner as AdaptiveReplanner (adaptive arm)
  participant Env as SimulationEnvironment
  participant Defense as DefenseModel
  participant Log as Event recorder
  loop each attempt, until terminal
    Runner->>Env: reset()
    Runner->>Planner: reset_attempt() (adaptive)
    Runner->>Planner: plan(state) (adaptive)
    Runner->>Policy: select next legal node / route action
    Runner->>Env: step(next_node)
    Env->>Defense: decide(sensor_id)
    Defense-->>Env: outcome, detected, allowed
    Env-->>Runner: state and response
    Runner->>Log: decision, response, feedback events
    Runner->>Policy: update(state, action, reward, next_state, ...)
    opt adaptive policy
      Runner->>Planner: observe_block(edge), then plan(updated state)
    end
    Runner->>Log: q_updated, replan, route completion / terminal
  end
```

### Defensive feedback and Q update

```mermaid
flowchart LR
  A[Legal attempted edge] --> B{Destination has sensor?}
  B -->|No| C[NOT_DETECTED; allowed]
  B -->|Yes| D[Detection draw]
  D -->|No detection| C
  D -->|Detected| E[Block draw]
  E -->|Not blocked| F[DETECTED; allowed]
  E -->|Blocked| G[BLOCKED; denied]
  C --> H[Reward and next state]
  F --> H
  G --> H
  H --> I[Tabular Q update for attempted state/action]
  H --> J{Adaptive replanning?}
  J -->|Yes| K[Record observed blocked edge; rank remaining paths]
  J -->|No| L[Continue Q policy or finish attempt]
  K --> M[Select next edge in chosen route]
```

### Adaptive replanning

```mermaid
flowchart TD
  S[Attempt begins or defense feedback observed] --> R[Enumerate simple directed paths to database]
  R --> Q[Score each path with discounted current Q values]
  Q --> B{Observed blocked edge in this attempt?}
  B -->|No| PICK[Select highest score; seeded tie break]
  B -->|Yes| U{An unblocked path remains?}
  U -->|Yes| AVOID[Exclude routes using blocked edge]
  U -->|No| RETRY[Re-enable routes; subtract 5 per prior blocked edge]
  AVOID --> PICK
  RETRY --> PICK
  PICK --> ACT[Execute first edge only]
  ACT --> S
  ACT --> DONE[Stop at database, dead end, or decision limit]
```

### Event and results flow

```mermaid
flowchart LR
  ENG[Engine events] --> LIVE[Live Simulation viewer]
  ENG --> SAVE[outputs/runs/<run_id>/events.json]
  SAVE --> REPLAY[Replay cursor]
  HIST[Historical attempt logs] --> REBUILD[src.timeline rebuild]
  REPLAY --> MAP[webui.runs.map_view]
  REBUILD --> MAP
  REPLAY --> TLINE[Timeline & Analysis]
  REBUILD --> TLINE
  EXP[Experiment runners] --> CSV[Summary and event files]
  CSV --> LOAD[webui.data and research_dashboard]
  LOAD --> DASH[Real Results]
```

### Simulation-to-Timeline selection

```mermaid
flowchart LR
  LIVE[Current live event cursor] --> HANDOFF[run_id + attempt_id + event_id]
  HANDOFF --> SESSION[Session-scoped run registry]
  SESSION --> SELECTED[Timeline source selector]
  SAVED[Saved outputs/runs] --> SOURCES[webui.sources]
  HIST[Historical attack_evolution logs] --> SOURCES
  SOURCES --> SELECTED
  SELECTED --> EVENTS[Ordered source event sequence]
  EVENTS --> MAP[Map, timeline, inspector share one selected event]
```

## Simulation and learning contracts

### Versioned graph

[`src/network_model.py`](../src/network_model.py) constructs a NetworkX `DiGraph`. `TOPOLOGY_V1` has six nodes; V2/V3/V3_R2 use the larger server graph. V3_R2 has 9 nodes and a cyclic, directed edge set. An edge is an allowed attempted transition, not evidence that a transition succeeded. `topology_fingerprint()` hashes node metadata plus directed edges. V3_R2 experiment output records its fingerprint and identifies Sensor C as disabled.

For the V3_R2 seed-123 experiment, the recorded route starts `attacker → internet → mail_server → file_server`; the defense blocks `file_server → internal_server`; the attempt stays on `file_server`, replans, and then reaches `database` directly. See [the evidence event sample](../poster_assets/data/seed123_attempt1_event_evidence.json) and [the source experiment directory](../outputs/experiments_aae_adaptive_replanning_v1/seed_123/a_strong_b_weak/adaptive_replanning_full/).

### Environment and defense

`SimulationEnvironment.reset()` returns the attacker to the entry node and resets attempt-level defense state. `available_actions()` returns outgoing graph successors while active. `step(node)` rejects non-neighbors with `ValueError`; it asks the defense model for the sensor attached to the destination. Allowed transitions advance `current_node` and `progress_steps`. A blocked transition records the attempted destination but leaves the current node and progress unchanged; `decision_count` still increments. Reaching the database, reaching a dead-end node, or reaching the configured decision cap terminates the attempt. This distinction makes blocked attempts retryable in this implementation.

[`src/defense_model.py`](../src/defense_model.py) samples detection first, then conditional blocking. `DETECTED` can still allow movement. Scenario probabilities and the optional tightening modifier are defined in [`src/scenarios.py`](../src/scenarios.py). Sensor C belongs to V3-family target nodes and is disabled in the saved adaptive experiment. Exact scenario configuration is also visible through [`webui/scenario_info.py`](../webui/scenario_info.py).

### Agent, states, action choice, and update

`QLearningAgent` stores values as `q_table[((scenario, node, defense_mode, progress_steps), action)]`. Scenario-aware tables use the literal scenario name; scenario-agnostic tables use `*`. The state retains a boolean persistent detection signal (`defense_mode`), rather than the last outcome string. In `feedback_ablation`, that state bit is collapsed to `False`; the simulation still physically blocks transitions. Q-values default to `0.0` when a state/action has no entry.

`select_action` selects uniformly among legal actions during epsilon exploration, or uniformly among legal actions tied at the maximum Q-value otherwise. Inference/live and attack-evolution calls use greedy selection (`training=False`), so there is no epsilon exploration then. The adaptive planner uses these Q values as route scores and a deterministic path sort plus seeded random selection only for exact score ties.

The default learning parameters are `alpha=0.1`, `gamma=0.95`, `epsilon=1.0`, `epsilon_min=0.05`, and `epsilon_decay=0.995`. Training decays epsilon once per episode. For a terminal transition or an empty next action set, `future_q=0`; otherwise it is the maximum available next-action value. The update is:

\[
Q(s,a) \leftarrow Q(s,a) + 0.1\,[r + 0.95\max_{a'}Q(s',a') - Q(s,a)]
\]

and terminal target is just `r`. [`src/rewards.py`](../src/rewards.py) assigns `BLOCKED=-5`, `DETECTED=-1`, and `NOT_DETECTED=+1`; an allowed database transition adds `+10`. The feedback-ablation reward mode sets the base outcome term to zero but leaves the database bonus intact. A learning update can move a Q value without changing the greedy action.

### Attempt lifecycle and learning persistence

An attempt is one reset/episode. `run_session()` reuses a Q-learning agent across attempts, so live adaptive/Q runs can carry updates from one attempt to the next. The replanner clears only its temporary blocked-edge counts at each attempt boundary. An experiment arm initializes from its designated saved training table, then evolves a separate output table. Source tables are hashed and retained; the runner does not overwrite the training results. The no-learning rule-only arm uses a frozen training table.

## Adaptive planner

[`src/adaptive_replanner.py`](../src/adaptive_replanner.py) enumerates NetworkX simple directed paths from the current node to `database`. For each route it scores edges at hypothetical states with the current scenario, persistent defense bit, and progress advanced by the edge offset. It adds `gamma ** offset * Q(state, action)` for each route edge. Because each Q value already contains downstream value, the sum is explicitly a planning heuristic rather than a calibrated return.

After an observed block, `observe_block(from_node, to_node)` increments an attempt-local edge count. If `avoid_blocked_edges=True` and any simple route avoids all observed blocked edges, every route containing one of those blocked edges is ineligible. If no route remains, all routes become eligible and each prior block on that route costs 5 score points. The planner picks the highest score; exact ties use the agent RNG. The chosen plan records the top five eligible candidates, the unrestricted Q-best route, avoided edges, whether fallback was used, and whether the choice was tied.

The session executes only the first edge of a plan. It then observes a new response, updates Q when learning is enabled, and plans again. Route selection changes can therefore be caused by (a) Q values changing, (b) temporary observed-block avoidance, (c) retry fallback penalties, or (d) a planning tie break. They are not all evidence of a learned preference change.

## Events, replay, and result processing

The session event stream uses `event_type`, `run_id`, `attempt`, `attempt_id`, `event_id`, `event_index`/`sequence_number`, simulation tick, phase, topology, and experiment metadata. Depending on the policy and step, events include `attempt_start`, `route_replanned`, `action_selected`, `decision_made`, `defense_responded`, `feedback_observed`, `q_updated` or `q_update_skipped`, `route_completed`, `attempt_terminated`, and `attempt_end`. Event IDs are stable within a generated run; event indices provide ordering. The meaning of specific optional fields depends on event type.

`SessionStream` computes incrementally for the live viewer. `run_session()` consumes the same event generator to completion. Saving writes a new run folder and refuses to overwrite existing data. `src.timeline` normalizes the records and describes events. Historical CSV reconstruction can only show fields actually present in the CSV; missing sensor IDs or future-Q fields are not fabricated. `webui.replay_state` resolves cursor and selection, and `webui.runs.map_view` derives visited/current/blocked/reached states from event prefixes. `timeline_handoff()` carries the current run, attempt, and event selection to Timeline & Analysis.

Historical experiment runners write CSV summaries and decision logs, JSON events and Q tables, a run configuration, and experiment manifests. `src.provenance` provides hashing/manifest helpers. `webui.data` and `webui.research_dashboard` discover, validate, aggregate, and filter the saved material; charts are built by `webui.charts`. Data is loaded from files as they exist; a dashboard is not itself a new simulation.

## Worked API examples

### Run one simulated episode with an existing Q table

```python
from src.network_model import TOPOLOGY_V3_R2, build_network
from src.q_learning_agent import QLearningAgent
from src.session import run_session

agent = QLearningAgent(seed=123)
agent.load("outputs/experiments_v3_r2/sensor_c_off/seed_123/training_scenario_aware/q_table.json")
result = run_session(
    agent, "a_strong_b_weak", attempts=1, seed=123,
    max_decisions=10, learn=True, topology_id=TOPOLOGY_V3_R2,
    adaptive_replanning=True, run_id="guide-seed-123",
)
assert result.summaries[0]["terminal_reason"] in {
    "reached_database", "dead_end", "max_decisions",
}
```

`run_session` owns the environment, selects legal actions from its topology, records each transition, and returns summaries/events. `AdaptiveReplanner` is constructed internally when `adaptive_replanning=True`; callers can also instantiate it directly with an agent and graph.

### A blocked transition and its update

For seed 123, attempt 1, decision 4 is `file_server → internal_server`. The saved response is `BLOCKED`, `transition_allowed=False`, and `current_node_after=file_server`; reward is `-5`. `q_updated` records `q_before=3.429807750367398`, `future_q=10.999999999593854`, `target=5.44999999961416`, `alpha=.1`, and `q_after=3.631826975292074`. The agent did learn a lower-than-target value for the attempted edge, but the increase from the starting Q value occurs because the target (`-5 + .95*10.999...`) is still above that pre-update value. The actual immediate route change is explicitly tagged `temporary_block_avoidance`: the planner excludes `file_server → internal_server` while another database path exists. It then chooses `file_server → database`, which succeeds.

The recorded events are `attack-a_strong_b_weak-seed123:25` (defense), `:27` (Q update), `:29` (replan), `:30` (action selection), `:32` (final defense response), and `:36` (attempt termination). These are event IDs in that source run, not global identifiers.

### Rebuild a historical event source and result table

```python
from pathlib import Path
import pandas as pd
from src.timeline import events_from_attempt_log

folder = Path("outputs/experiments/seed_123/attack_evolution/a_strong_b_weak")
events = events_from_attempt_log(
    pd.read_csv(folder / "attempt_log.csv"),
    pd.read_csv(folder / "attempt_summary.csv"),
    run_id="seed-123-historical",
)
```

For standard experiment folder loading, `webui.data.load_attack_run(seed_dir, scenario)` returns validated log, summary and Q table load results. In the UI, source discovery is performed by `webui.sources`; selecting a live simulation item opens that exact event position in Timeline & Analysis.

### Generate a new adaptive comparison safely

```bash
python -m src.run_adaptive_replanning_experiment --seeds 7 42 99 123 2026 --attempts 40
```

The runner refuses to write into a non-empty destination. Its default destination is `outputs/experiments_aae_adaptive_replanning_v1`; the checked-in checkout already contains that experiment, so choose a new `--output` path before rerunning. The poster assets in this delivery use the existing saved results and do not invoke the runner.

## File-by-file reference

The [module and test index](code_reference/MODULE_INDEX.md) captures the complete maintained Python tree, AST-visible classes/functions, import dependencies, and test catalogue. Key engine entry points are:

| File | Key responsibilities / APIs | Reads or writes / callers |
|---|---|---|
| [`src/network_model.py`](../src/network_model.py) | `topology_edges`, `build_network`, `topology_fingerprint`, graph hash | Imported by environment, map, experiment runner, and topology tests. |
| [`src/defense_model.py`](../src/defense_model.py), [`src/scenarios.py`](../src/scenarios.py) | `DefenseModel`, outcome enum, sensor/scenario definitions, configured defense factory | Called by environment; scenario data shown by UI and tests. |
| [`src/simulation_environment.py`](../src/simulation_environment.py) | `SimulationState`, reset, legal actions, `step`, terminal state | Called by session engine; returns a state and defense response. |
| [`src/q_learning_agent.py`](../src/q_learning_agent.py) | state key, action choice, Q read/update, epsilon decay, save/load | Used in training/evaluation/session/planner; JSON Q-table IO. |
| [`src/adaptive_replanner.py`](../src/adaptive_replanner.py) | `RoutePlan`, reset, block observation, simple-path scoring and selection | Called from attack evolution/session policy path; no disk writes. |
| [`src/session.py`](../src/session.py) | `run_session`, `SessionStream`, incremental and complete event generation | Used by app and experiment workflows; creates event/summaries in memory. |
| [`src/timeline.py`](../src/timeline.py) | event normalization, historical conversion, decisions, descriptions, update checks | Used by replay inspectors and analysis; reads files only through provided data. |
| [`src/training.py`](../src/training.py) | multi-episode training, epsilon schedule, training outputs | CLI writes training CSV/JSON/Q table. |
| [`src/attack_evolution.py`](../src/attack_evolution.py) | attack evolution from existing Q table; saves events, logs, updated Q table | Called by the experiment runner; source Q table is preserved. |
| [`src/run_adaptive_replanning_experiment.py`](../src/run_adaptive_replanning_experiment.py) | six-arm experiment comparison across seeds | Reads saved training Q tables; writes versioned isolated experiment outputs. |
| [`webui/viewer.py`](../webui/viewer.py) | live/recorded viewer state, controls, timeline handoff | Called by Simulation page; recorded playback does not invoke the engine. |
| [`webui/network_map.py`](../webui/network_map.py) | SVG graph rendering and accessible labels/styles | Uses real graph edges plus event-derived state. |
| [`webui/data.py`](../webui/data.py), [`webui/sources.py`](../webui/sources.py) | source enumeration, schema-aware tabular loading and filtering | Used by Timeline and Real Results pages. |
| [`webui/research_dashboard.py`](../webui/research_dashboard.py) | experiment dashboard data and charts composition | Called by Real Results page; no experiment execution. |

For all other source functions, imports, classes, and test association, see the generated index. Existing focused documents linked above provide additional design detail. The interface manual explains the current user-visible controls and expected output.

## Configuration, generated files, and tests

### Configuration and UI assets

`requirements.txt` lists NetworkX, Streamlit, Pandas, Matplotlib, and pytest. The Streamlit entrypoint is `app.py`; `webui/theme.py` installs CSS/JS and a session theme selector; `webui/tokens.py` contains shared palettes. `webui/components/ambient.js` draws decorative background motion only. The two `index.html` component assets render the browser-side timeline/network views and receive data from Python components. The SVG logos are static first-party visual assets.

The repository has no packaging metadata or separate service entrypoint. Run from the repository root so relative output paths resolve consistently. The Python source requires 3.10+ syntax; use the project's dependency file for the active environment.

### Generated material and naming

- `outputs/experiments/seed_<seed>/` contains historical training/evaluation/attack-evolution output and manifests. Earlier `outputs/` top-level folders are preserved legacy results; do not silently mix them with current experiments.
- `outputs/experiments_v3_r2/sensor_c_off/seed_<seed>/` stores training arms, including Q tables used by the adaptive comparison.
- `outputs/experiments_aae_adaptive_replanning_v1/seed_<seed>/<scenario>/<arm>/` stores `run_config.json`, `events.json`, `attempt_summary.csv`, decision-level `attempt_log.csv` and evolved table files when applicable; root includes a comparison summary and manifest.
- `outputs/runs/<run_id>/` is created by the UI save action. `run.json` describes run configuration and summary; `events.json` is replay input. Existing run IDs are not overwritten.
- `outputs/training_*`, `outputs/evaluation*`, `outputs/loso/`, `outputs/audits/`, and `outputs/experiments/extended_runs/` are generated research data with their own command/schema. Their raw contents should remain separate from poster-curated extracts.
- `.venv/`, Python bytecode/cache directories, pytest cache, Streamlit local state, UI smoke logs, and temporary dashboard QA folders are machine-local or temporary, not maintained source.

Experiment outputs are scientific records. The runners use isolated destination paths and refuse existing non-empty targets. This guide and poster generator read the saved data; they do not regenerate or overwrite it.

### Tests and what they cover

Run `python -m pytest` from the project root. Tests are grouped by actual module contract: graph/topology (`test_network_model`, `test_v3_r2`), defense/scenario/environment/reward (`test_defense_model`, `test_scenarios`, `test_simulation_environment`, `test_rewards`), Q and adaptive behavior (`test_q_learning_agent`, `test_adaptive_replanning`, `test_feedback_loop`, `test_adaptive_replanning_source`), training and experiments (`test_training`, `test_run_experiments`, `test_v3_experiments`, `test_loso_protocol`, `test_route_survey`), event/timeline/handoff (`test_timeline_*`, `test_live_run_timeline_handoff`, `test_session`, `test_trace_and_network`), UI/data/chart contracts (`test_ui_*`, `test_webui_*`, `test_visual_pages`, `test_research_dashboard`, `test_platform_contract`, `test_q_lab`), and metrics/evaluation/audits. The [module and test index](code_reference/MODULE_INDEX.md) has the exact file inventory. Tests verify software contracts, not empirical superiority.

## Related guides

- [Algorithm and research explanation](AAE_ALGORITHM_AND_RESEARCH_EXPLANATION.md)
- [Platform user manual](AAE_PLATFORM_USER_MANUAL.md)
- [Poster results and captions](AAE_POSTER_RESULTS_AND_CAPTIONS.md)
- [Poster figure catalog and provenance](../poster_assets/POSTER_FIGURE_CATALOG.md)
