# Adaptive Attack Evolution

An isolated research simulation. A tabular Q-learning agent tries to reach a target
in a versioned directed graph guarded by probabilistic sensors. The original graph
has six nodes; `aae_v3_r2` has nine nodes and 24 directed edges, including cycles.
Attempts are recorded. A blocked move leaves the agent at its current node and the
attempt can continue from there, subject to its decision limit. Nothing here touches
a real system.

**Research question.** When an attacker sees only the outcome of its own moves, does a
simple learned value function change its route choices across attempts, and what does
it learn under different defense configurations? How does it compare with fixed and
random routing?

## Quick start

Run every command from the project root. The development environment used Python 3.14; the code
uses `X | None` annotations, so Python 3.10 or later is required. `requirements.txt` lists the
runtime dependencies (NetworkX, Streamlit, Pandas, Matplotlib) and pytest for the test suite.

```bash
python -m pip install -r requirements.txt
python -m pytest
python -m src.run_experiments --seeds 42 123 2026   # historical experiment outputs
streamlit run app.py                                 # the platform: Enter Platform, then Simulation
```

The sidebar has five pages: **Overview**, **Simulation**, **Timeline & Analysis**,
**Real Results**, and **Method & Limitations**. Network maps appear inside the
Simulation and Timeline workspaces.

## What the platform shows, and how to tell the kinds apart

Every page labels its content with one of these badges.

| Badge | What it is | Source |
|---|---|---|
| **LIVE ENGINE** | Computed when you press Start simulation. Calls the same engine as the experiments. Not saved unless you press Save. | `src.session.SessionStream` |
| **RECORDED RUN** | Replayed from the events file of a run you saved. Playback steps through the recorded events; it never re-simulates. | `outputs/runs/<run_id>/events.json` |
| **HISTORICAL RESULTS** | Output of a completed experiment (training, evaluation, attack evolution). | `outputs/experiments/seed_<n>/` |
| **ILLUSTRATIVE** | A hand-written walkthrough from the original team demo. Not a run. | `webui/walkthrough.py` |
| **CONCEPTUAL** | Explanations and diagrams of the method. Not connected to any run. | page text |

The Q-Learning Lab is a teaching tool. Its calculator is not an experiment. The section
"Recorded update" in the same page shows a real update taken from a recorded event.

## Using the platform

1. The cover page shows the title and the feedback loop. Press **Enter Platform**.
2. **Simulation**: choose a scenario, a policy and the run size, then press **Start simulation**.
   The engine produces attempts one event at a time. The status line reads Ready, Running,
   Paused, Completed or Failed. **Pause** stops progress and **Resume** continues the same run.
   **Restart** recomputes the run from its seed. A saved run is never overwritten by a restart.
   **Step** moves one event by hand; the playback speed sets how many events each tick reveals.
   Press **Save this run** to keep a run; saved runs are written to `outputs/runs/` and replayed
   under "Saved runs" without recomputation.
3. **Timeline & Analysis**: ordered events for a saved run or historical log. Selecting an event
   moves the map to that recorded event. Attempt comparison, defensive outcomes and strategy
   changes are on the same page.
4. **Real Results**: the saved batch experiments (historical). **Method & Limitations**: the method,
   the Q-learning lab (a teaching tool), and the illustrative walkthrough.

The live map and timeline are on **Simulation**. Timeline & Analysis replays the selected
recorded source; it does not rerun the simulation.

Notes on the cover and sidebar: the cover page is a plain landing screen; the sidebar appears
after entering. Refreshing the browser starts a new session and returns to the cover page.
Background motion is decorative (a slow drift of the grid) and does not depict network activity.

## Architecture

| Component | Files | Responsibility |
|---|---|---|
| Network model | `src/network_model.py` | Versioned directed graph. The map is drawn from the selected graph. |
| Scenarios and defense | `src/scenarios.py`, `src/defense_model.py` | Sensor probabilities, detection boost, the outcome draws. |
| Environment | `src/simulation_environment.py` | Episode state, allowed moves, terminal reasons, event log. |
| Reward | `src/rewards.py` | One reward function for training, evaluation and attacks. |
| Agent | `src/q_learning_agent.py` | State keys, action selection, Q-update, save/load. |
| Session engine | `src/session.py` | Runs attempts and records every event. Used by live runs, saved runs and attack evolution. |
| Strategy criterion | `src/strategy.py` | Classifies strategy changes from recorded decisions. |
| Timeline | `src/timeline.py` | Event schema; rebuilds events from historical logs; Q-update check. |
| Training / evaluation | `src/training.py`, `src/evaluate_agent.py`, `src/baseline_policy.py`, `src/metrics.py` | Learning over training scenarios; greedy evaluation against Random and Fixed. |
| Attack evolution | `src/attack_evolution.py` | Writes the attack CSV files from a session. |
| Experiment pipeline | `src/run_experiments.py` | Runs everything for seeds; writes manifests with hashes. |
| Route survey | `src/route_survey.py` | Runs learning sessions over saved tables and classifies route changes. |
| Dashboard | `app.py`, `pages/`, `webui/` | Streamlit interface. `webui/network_map.py` draws the map; `webui/runs.py` maps events to map states; `webui/sources.py` lists recorded sources. |

## The simulation

**Goal.** Every attempt tries to reach the database. The environment fixes this goal.
Other goals are not supported by the model.

**Topology.** `src/network_model.py` contains the original six-node graph and expanded
revisions. `aae_v3_r2` has nine nodes, 24 directed edges and cycles; see
[`docs/network_design.md`](docs/network_design.md) for its full edge list. Sensor
outcomes are evaluated for attempted transitions into guarded destination nodes.

**Defense.** Two draws per guarded transition: `P(detected) = detect_prob`, then
`P(blocked | detected) = block_prob`. Outcomes: `NOT_DETECTED` (allowed), `DETECTED`
(allowed, seen by the defense), `BLOCKED` (rejected; the agent stays at its source and
may try another outgoing edge). The `tightening` scenario raises P(detected) by 0.3
after the first detection in an attempt.

**Scenarios.** Training: `a_strong_b_weak`, `b_strong_a_weak`, `balanced`. Held out:
`a_very_strong`, `b_very_strong`, `weak_both`, `tightening`.

**Terminal reasons.** Reaching the database, reaching a dead end, or hitting the
configured decision limit. A blocked move leaves the agent where it was; the
destination is never entered. It still counts as a decision, so it can consume the
last allowed decision of an attempt.

## Learning

**State key.** `(scenario, node, previous_outcome, steps)`. The route decision at
`web_server` is `(scenario, "web_server", "NOT_DETECTED", 2)`. The scenario-agnostic table
replaces the scenario with `*`.

**Reward.** BLOCKED −5, DETECTED −1, NOT_DETECTED +1, plus +10 for an allowed move into
the database. A blocked move never reaches the database.

**Update.** `Q(s,a) ← Q(s,a) + α·[r + γ·max_a′ Q(s′,a′) − Q(s,a)]` for the action taken.
Terminal moves use `target = r`. α = 0.1, γ = 0.95.

**Policies.**

| Use | Action selection | Updates the table? |
|---|---|---|
| Training | ε-greedy; ε from 1.0, ×0.995 per episode, floor 0.05 | yes |
| Live or saved run, learning on | greedy | yes, in memory only |
| Live or saved run, learning off | greedy | no |
| Evaluation | greedy | never |
| Random / Fixed | uniform random / documented node-to-action priority | never |

The source table on disk is never modified by a live run. Attack evolution writes its
updated table to a separate file.

## Path evolution and strategy changes

Each recorded `decision` event carries the Q-values before the decision, the greedy
action, whether there was a tie, the outcome, the reward and the Q-value after.
`src/strategy.py` compares each decision state with its previous visit. Each change
records whether it happened within one attempt or across attempts:

1. **`preferred_action_changed`** — the unique highest-valued action changed and the
   current decision followed the new preference. Use `scope` to distinguish a local
   within-attempt policy change from a cross-attempt change.
2. **`tie_break_change`** — the chosen action changed but at least one decision had a
   tie. No unique learned preference existed; this is a random tie-break.
3. **`unexplained_choice_change`** — the chosen action changed without a preference
   change or a tie.

A **route change** is a change in the route chosen at the first choice point of
consecutive attempts. Only route changes of kind 1 are learned changes.

Q-value updates that leave the preferred action unchanged are counted separately as
`value_updates_without_preference_change`. They are learning, not a change of strategy.

Exploration is not present in live or attack runs (greedy), so no exploration-driven
change is possible there. Training uses ε-greedy, but training is not analysed for
route changes.

## Recorded events and timelines

`run_session` records three event types, each with `run_id` and a session-wide
`event_index` (no wall-clock time):

- `attempt_start` — attempt number, start node, environment seed.
- `decision` — from/to node, state key, available nodes, Q-values before, selected
  Q, greedy action, tie flag, defense outcome, sensor, reward, Q after, the update's
  target and future value, whether the attempt terminated, and the terminal reason.
- `attempt_end` — final node, terminal reason, steps, total reward, reached database,
  first-choice route.

A **saved run** (Simulation page → Save this run) writes `outputs/runs/<run_id>/`
with `run.json` (configuration, source-table hash, summary, strategy analysis) and
`events.json`. Saving never overwrites an existing run.

A **historical experiment** timeline is rebuilt from `attempt_log.csv` and
`attempt_summary.csv`. The log does not store sensor IDs or the future value, so those
fields stay empty and the Q-update of such events is shown as not checkable.

`webui/runs.map_view` derives the map state for a chosen event from the events alone:
visited nodes, the current node, the blocked target, the selected transition, earlier
attempts' routes, strategy-change edges, the sensors with a recorded detection, and
observed per-node counts.

## Running

| Task | Command |
|---|---|
| Install | `python -m pip install -r requirements.txt` |
| Tests | `python -m pytest` |
| Historical experiments (3 seeds, about 8 s each) | `python -m src.run_experiments --seeds 42 123 2026` |
| Route-change survey | `python -m src.route_survey --attempts 200` |
| Training only | `python -m src.training --episodes 1000 --seed 42 --output-dir outputs/training_multiscenario` |
| Scenario-agnostic training | `python -m src.training --episodes 1000 --seed 42 --scenario-agnostic --output-dir outputs/training_agnostic` |
| Attack evolution (writes CSV logs) | `python -m src.attack_evolution --scenario a_strong_b_weak --attempts 50 --seed 42 --q-table outputs/training_multiscenario/q_table.json --output-dir outputs/attack_evolution_demo` |
| Evaluation | `python -m src.evaluate_agent --episodes 1000 --seed 42 --q-table outputs/training_multiscenario/q_table.json --output-dir outputs/evaluation_demo` |
| Platform | `streamlit run app.py` |

Importing any module does not run an experiment or write a file (tested).

### Where things are saved

```
outputs/experiments/seed_<n>/         historical experiments (run_experiments)
  manifest.json                       configuration, file list, SHA-256 hashes
  training_scenario_aware/            q_table.json, training_results.csv, event_log.json, run_config.json
  training_scenario_agnostic/         same, shared state keys
  attack_evolution/<scenario>/        attempt_log.csv, attempt_summary.csv, q_table_evolved.json, run_config.json
  evaluation_held_out/                evaluation_results.csv, plots/
  evaluation_in_distribution/         evaluation_results.csv (training scenarios, control)
outputs/experiments/extended_runs/    longer runs and the route-change survey
outputs/runs/<run_id>/                runs you saved on the Simulation page
```

Older folders in `outputs/` (for example `outputs/q_table.json`, `outputs/training_1000/`,
`outputs/attack_evolution/`, `outputs/evaluation/`) were written by earlier code. They
are kept unchanged, are not read by the platform, and are not comparable with the
current results. The loader rejects Q-tables without a scenario field.

## Scientific checks and their scripts

| Check | Command | Output | Test |
|---|---|---|---|
| Q-table key audit (scenario names in keys, held-out coverage, tie analysis) | `python -m src.audit_scenario_keys` | `outputs/audits/scenario_key_audit/` | `tests/test_scenario_key_audit.py` |
| Leave-one-scenario-out evaluation (three folds, seeds 42, 123, 2026) | `python -m src.loso --seeds 42 123 2026` | `outputs/loso/` | `tests/test_loso_protocol.py` |
| Route-change survey over saved tables | `python -m src.route_survey --attempts 200` | `outputs/experiments/extended_runs/route_change_survey/` | `tests/test_route_survey.py` |

The LOSO protocol trains each fold from an empty table on the two other training scenarios,
saves the table, reloads it for evaluation, and evaluates only on the held-out scenario. The
scenario-aware variant cannot transfer to a scenario it has no entries for, so its held-out
result equals Random by construction. The scenario-agnostic variant is 9 to 11.5 percentage
points below Random on the two route-sensitive folds, in all three seeds. Read
`docs/loso_evaluation.md` before drawing any conclusion from these folds.

## Reproducing the reported numbers

`python -m src.run_experiments --seeds 42 123 2026` regenerates every file under
`outputs/experiments/seed_*`. Re-running with the same code produced identical file
hashes in a different output folder (checked). The route survey is reproduced by
`python -m src.route_survey --attempts 200`.

## Results

All numbers come from the saved outputs named below. Mean ± standard deviation is over
three training seeds (42, 123, 2026); each seed's Q-learning policy uses its own table.
Evaluation: 1000 episodes per scenario and policy, evaluation seed equal to the training
seed.

**Held-out scenarios** (`evaluation_held_out`), success rate in %:

| Scenario | Q-learning (scenario-aware) | Q-learning (agnostic) | Random | Fixed |
|---|---|---|---|---|
| a_very_strong | 73.80 ± 1.05 | 80.63 ± 24.71 | 73.80 ± 1.05 | 52.57 ± 0.42 |
| b_very_strong | 72.97 ± 1.25 | 66.20 ± 23.21 | 72.97 ± 1.25 | 94.27 ± 1.10 |
| weak_both | 99.50 ± 0.10 | 99.50 ± 0.10 | 99.50 ± 0.10 | 99.50 ± 0.10 |
| tightening | 91.77 ± 1.27 | 91.77 ± 1.27 | 91.77 ± 1.27 | 91.77 ± 1.27 |

**Training scenarios, control** (`evaluation_in_distribution`):

| Scenario | Q-learning (scenario-aware) | Q-learning (agnostic) | Random | Fixed |
|---|---|---|---|---|
| a_strong_b_weak | 97.67 ± 0.40 | 90.63 ± 12.59 | 86.97 ± 0.40 | 76.93 ± 0.91 |
| b_strong_a_weak | 97.67 ± 0.40 | 83.97 ± 11.47 | 87.40 ± 0.78 | 97.67 ± 0.40 |
| balanced | 89.63 ± 1.17 | 89.63 ± 1.17 | 89.63 ± 1.17 | 89.63 ± 1.17 |

**Route-change survey** (`extended_runs/route_change_survey`): 200 greedy attempts with learning
on, starting from each saved table. The route is the choice at `web_server`. "Learned" changes
move to the unique preferred action after a non-tie decision; "tie-break" changes follow a random
tie in the previous attempt.

| Table | Scenario | Route changes, seeds 42 / 123 / 2026 (learned + tie-break) | Final route, all seeds |
|---|---|---|---|
| scenario-aware | a_strong_b_weak | 0 / 0 / 0 | server_b |
| scenario-aware | b_strong_a_weak | 0 / 0 / 0 | internal_server |
| scenario-aware | a_very_strong (held out) | 2+0 / 0+1 / 0+1 | server_b |
| scenario-aware | b_very_strong (held out) | 2+1 / 0 / 0 | internal_server |
| agnostic | a_strong_b_weak | 0 / 0 / 5 (all learned; seed 2026 includes two reversals) | server_b (136 of 200 attempts in seed 2026; 64 on internal_server) |
| agnostic | b_strong_a_weak | 1 / 1 / 0 | internal_server |
| agnostic | a_very_strong | 0 / 0 / 1 | server_b |
| agnostic | b_very_strong | 1 / 1 / 0 | internal_server |

No unexplained changes occurred. See `summary.csv` and `strategy_changes.csv` in that folder.

**Attack evolution** (`outputs/experiments/seed_<n>/attack_evolution`, 50 attempts per seed,
learning on, scenario-aware table): the route stayed on the same node in every seed for
both scenarios, with 0–2 blocks per 50 attempts.

**Training** (mean over the last 100 episodes): scenario-aware success 96%, 93%, 94% for
seeds 42, 123, 2026; scenario-agnostic 88%, 80%, 84%.

### What the results do and do not show

- **In the training scenarios**, the scenario-aware policy chooses the route that suits the
  scenario. On `a_strong_b_weak` it beats Random and Fixed in every seed. On `b_strong_a_weak`
  it beats Random in every seed and ties the documented Fixed priority, which follows the
  Internal Server route for this topology.
- **On held-out scenarios** the scenario-aware table has no learned values. Its evaluation
  is identical to Random. Any route change on a held-out scenario in the survey happens
  *during* the session, as the learning update creates values from nothing. It is online
  adaptation to that session, not generalisation from training. The survey's first
  attempts on `a_very_strong` tie and are chosen at random; later attempts follow the
  learned preference.
- **The agnostic table** learns one route preference that depends on the training seed.
  Its held-out results therefore have large standard deviations.
- **Learned route changes do happen, and they can oscillate.** In seed 2026 with the agnostic
  table, `a_strong_b_weak` changes route five times: internal_server → server_b → internal_server
  → server_b → internal_server → server_b. It ends on server_b, the better route there, after
  136 of 200 attempts; the switches come from blocks and rewards that move two close values
  past each other. In seed 42 the agnostic table starts on server_b for `b_strong_a_weak` (the
  worse route there) and one learned change, at attempt 73, moves it to internal_server (the
  better one). The survey does not prove convergence to the best route.
- `weak_both` and `tightening` have symmetric sensors, so the route makes no difference and
  every policy ties.
- These baseline results come from the original six-node topology with configured probabilities. They say
  nothing about real networks.

## Testing

```bash
python -m pytest
```

The suite covers the engine and session stream, strategy criteria, timeline reconstruction, map
states, saved-run integrity, the Q-table audit, the LOSO leakage controls, scenario labels, run
status, and the Streamlit pages (through Streamlit's AppTest harness). Browser checks are
described under Verification below; they are not part of the automated suite.

## Verification

Browser checks (a preview browser driven from the development environment) covered: the cover page, entering the
platform, starting a live run, watching events arrive automatically, Pause and Resume (the same run
continued), a Step change, the speed setting (events per tick), a run reaching Completed with the
engine's own final state, timeline selection moving the map to the matching recorded transition, and
the Overview, Network Map, Real Results and Method pages. Known gaps are listed under Limitations.

## Limitations

- The goal is fixed (database). The environment does not support other goals.
- The scenario-aware table does not generalise to held-out scenarios; any adaptation there
  happens within the session.
- Learned route changes occur and can oscillate (see the survey). No convergence guarantee is claimed.
- Three training seeds; variation is reported as standard deviation, with no statistical
  tests and no confidence intervals.
- The reward values are a design choice of the project.
- Historical attack logs do not store sensor IDs or future values, so some timeline fields
  and Q-update checks are unavailable for them.
- Live runs are not cancellable mid-run; the engine runs to completion (they are short).
- The walkthrough and the diagrams are illustrative.
- The Google Fonts import needs internet access; otherwise system fonts are used.

- The live map and timeline are on Simulation only. Timeline & Analysis is a recorded-source replay.
- Playback speed is limited by Streamlit's rerun time: a tick takes roughly one second in the
  development browser, so the speed setting controls events per tick, not wall-clock rate. Engine
  work per tick is under 5 ms.
- Refreshing the browser returns to the cover page (session state is not persisted).
- The Simulation page's "Save this run" completes the run in the engine before saving.
- The goal is fixed to the database; other goals are not supported by the environment.
- No new scenario definitions were added. Route-sensitive, held-out and route-invariant labels come
  from `src/scenarios.py`. Proposed new scenarios (both route orientations) require team approval.

## Documentation

- [docs/rl_environment.md](docs/rl_environment.md): environment, rewards, termination
- [docs/q_learning_agent.md](docs/q_learning_agent.md): state key, update rule, persistence, compatibility
- [docs/defense_model.md](docs/defense_model.md): outcomes and decision rule
- [docs/loso_evaluation.md](docs/loso_evaluation.md): leave-one-scenario-out evaluation, limitations
- [docs/interface.md](docs/interface.md): pages, sources, badges, playback

## Safety

All network nodes, transitions, and defensive outcomes are simulated. The prototype runs
in an isolated environment and does not interact with real target systems.

## Technology

Python, NetworkX, Streamlit, Pandas, Matplotlib, pytest.
