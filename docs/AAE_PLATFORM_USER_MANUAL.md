# AAE Platform User Manual

This beginner's guide follows the current Streamlit interface in this repository. The platform is an isolated research simulation. It does not connect to real networks. The interface labels live runs, saved replays, historical results, conceptual examples, and illustrations by source so those categories remain clear.

## 1. Prerequisites and installation

- Python 3.10 or later.
- A terminal opened in the repository root.
- Dependencies in [`requirements.txt`](../requirements.txt): NetworkX, Streamlit, Pandas, Matplotlib, and pytest.

Create and activate a virtual environment if needed, then install:

```bash
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## 2. Start the application

From the project root, run:

```bash
streamlit run app.py
```

Open the local address printed by Streamlit, usually `http://localhost:8501`. The first screen is the project landing page. Choose **Explore Platform** to open the app pages and sidebar. The sidebar can be collapsed with its arrow control.

## 3. Navigation and theme

The sidebar has five pages:

1. **Overview** — project status, a saved run summary, and project/topology/method tabs.
2. **Simulation** — configure and run a live session, train a table, or open a saved run.
3. **Timeline & Analysis** — choose live-session, saved-run, historical, or versioned adaptive event data.
4. **Real Results** — inspect compatible saved training/evaluation data using its four research tabs.
5. **Method & Limitations** — method, configured sensor probabilities, reproducibility details, reward calculator, training values, and limitations.

Use the **Theme** control in the sidebar (or on the landing screen) to switch between **Dark** and **Light**. The selection is held in the page session and added as `?theme=light` or `?theme=dark` to the local URL. Charts, maps, borders, inputs, text, and semantic event colors follow the chosen theme. The network background motion is decorative; it does not show current simulation traffic. Reduced-motion settings disable animation.

## 4. Overview

The Overview tabs are **Project Overview**, **Network Topology**, and **Research Method**. Project Overview summarizes the latest saved source available in the configured historical results directory, recent recorded activity, and shortcuts to Simulation and Results. It may show a saved historical experiment even when no live session is active. Network Topology describes the selected graph version. Research Method describes configured model mechanics. Treat these descriptions as method material; for an actual event, open Timeline & Analysis.

## 5. Configure a simulation

Open **Simulation**. Its tabs are **Configuration**, **Training**, and **Run Simulation**.

### Network version

Under **Network version**, choose `aae_v1`, `aae_v2`, `aae_v3`, or `aae_v3_r2`. Each identifier selects a different directed graph and compatible training data. The larger V3-family graphs include Sensor C on the Database node. This sensor is disabled by default; turn on **Enable Sensor C on Database** to use its configured detection and conditional block probabilities.

### Scenario, attempts, seed, and decisions

- **Scenario** selects the configured defense profile. The label indicates `train` or `test`, which describes the training split, not a real security rating.
- **Attempts** sets the number of attacker episodes, from 1 to 200.
- **Seed** initializes repeatable random draws for the simulation policy/defense path. Keep it fixed when reproducing a specific saved run configuration.
- **Maximum decisions per attempt** bounds attempted actions, including blocked attempts. A blocked move increments the decision count but leaves the simulated position and progress unchanged. An attempt can try another legal outgoing edge until it terminates or reaches the cap.
- **Learning feedback** offers Full defense feedback and (for V3-family networks) Feedback ablation. Adaptive Replanning requires Full defense feedback; the UI displays a warning and disables the run when an incompatible setting is selected.

### Policy selection

Choose one of the **Policy** radio options:

- **Trained Q-learning** reads a compatible saved table. The **Trained table** selector lists topology/sensor/feedback-compatible tables. **Update Q-values after each transition** controls whether this run learns in memory. The source table file remains read-only.
- **Adaptive Replanning (Feedback-Driven)** scores simple routes using current Q values, learns from feedback during the session, and temporarily avoids a just-blocked edge when another route remains. It can start from an empty table if no compatible table is available; the page labels that case.
- **Random** chooses among legal actions with its seeded random policy and does not learn.
- **Fixed (documented priority)** follows a fixed action priority and does not learn.

The starting graph, scenario probabilities, topology ID, and available actions constrain all policies. A displayed policy name does not imply real-world capability.

## 6. Training a new Q table

Select **Training**. Expand **Train a new Q-learning table** if it is closed. Choose training scenarios (all or one), episode count, training seed, maximum decisions, and feedback condition. Click **Train and save table**. The progress bar shows episode count and the latest scenario/reward/decision summary. The platform creates a new versioned folder under `outputs/ui_training/`; existing tables are not overwritten. When training ends, the page reports the folder and refreshes available tables.

Training is not the same as the Simulation run. It uses epsilon-greedy exploration and decays epsilon during episodes. The live Simulation policy choices are greedy at decision time; Adaptive Replanning also does route scoring.

## 7. Start and control a simulation

Open **Run Simulation** and review the displayed scenario, policy, attempt count, and decision cap. Click **Start simulation**. The status indicator identifies a live engine session. The event-driven view contains a network map, an event timeline, the selected event detail, learning-so-far counts, and a node inspector.

The viewer controls are:

- **Play** advances automatically; it changes to **Pause** while running.
- **Pause** stops automatic advancement but retains the current event and run state.
- **Next** reveals the next event; **Previous** moves one event backward.
- **Reset** restarts a live engine run from its seed, recomputing the run. When viewing a saved run, Reset returns the replay cursor to its beginning; it does not edit saved evidence.
- **Playback speed** controls how many events are revealed per tick in a live run; recorded replay offers its own speed selector.
- **Event scrubber** jumps to a recorded/produced event position. A manual jump pauses automatic play.
- **Attempt** selects an attempt in a completed or recorded run.
- **Inspect a node** opens that node's role and configured/observed information.

When a live session is complete, click **Save this run** to create `outputs/runs/<run_id>/run.json` and `events.json`. Saving does not replace an existing run. A live run that is not saved remains only in the current browser session. **Clear run from screen** removes it from the visible Simulation workspace; it is not the same as deleting a saved output folder.

Use **View This Run in Timeline & Analysis** to hand the current event position to the matching timeline source. It selects the same run, attempt, and event so the two pages remain linked. If the button is disabled, the session has not produced a selectable event yet.

To reopen a saved run, use **Saved runs**, select the run, and click **Open recorded run**. The viewer reads its event file; it does not recompute its outcomes.

## 8. Read the network and event colors

The map is built from the selected versioned directed graph. Arrows show allowed graph transitions, not proven successful transitions. Node state distinguishes current/visited, blocked target, and database reached. Sensor badges mark protected nodes.

The map legend and event inspector explain the selected state. Semantic roles are consistent across the platform: blue is the main action/current route, cyan is current movement/selection, violet is analysis/sensor context, green is a verified allowed/reached state, amber is learning or strategy annotation, and coral/red is a blocked or critical outcome. A displayed `DETECTED` result means the defense observed the move; it can still be allowed. `BLOCKED` means the attempted destination was not entered and position stayed at the source. The attempt may continue unless a terminal condition or decision cap ends it.

## 9. Q updates and replanned routes

The event inspector shows the attempted state/action, outcome, reward, and Q value before/after when the source contains these fields. A Q update is a value calculation; it does not automatically mean the action became the unique preferred action. With a bootstrapped target, even a negative immediate reward can produce a positive Q delta if the target exceeds the old Q value.

For Adaptive Replanning, the planner scores simple paths with current Q values. The next action is the first edge of the selected path. If an edge was just blocked, the planner avoids routes that use it whenever another simple database path exists. The event log records `route_change_cause` when available. Read that field with the Q values: a route change caused by `temporary_block_avoidance` is rule-driven avoidance, while `q_learning` indicates the route was selected based on changed Q scoring. A replanning event by itself does not imply that a unique Q preference changed.

## 10. Timeline & Analysis source selection

At the top of **Timeline & Analysis**, choose a **Recorded run**. Available sources include saved runs, temporary current-session/live runs, historical experiment logs, and the versioned adaptive experiment. A current-session source stays available during the session; a refresh starts a new session and removes temporary sources. Saved runs and experiment output folders remain available on disk.

Choose an **Attempt**, then select one of four workspaces:

### Attack Replay

The network map, event timeline, controls, and evidence inspector share a selected event. Use event markers/filter controls to narrow the timeline; select a marker or event strip item to update the map and inspector. The replay only displays recorded events. Historical CSVs may omit fields such as sensor IDs or future Q values; those values are shown as unavailable, never guessed.

Replay controls include **Play**, **Pause**, **Previous**, **Next**, **Reset**, **Speed**, and **Selected event in this attempt**. The timeline offers filters for outcome, detection, block, Q update, and verified strategy changes; it also offers event-sequence versus decision axes and zoom/fit.

### Path Analysis

Shows the actual allowed route, blocked branches, route choices across attempts where recorded, node/edge activity, and linked evidence. A blocked request remains separate from the path because it did not enter its destination. Use **Inspect** or **Replay this edge** controls to jump to related events.

### Defender Insights

Shows recorded outcome/sensor rates, the simulated exposure map, the next recorded decision sequence, sensor/node cards, and an evidence feed. These are counts from the selected event source. A later action following an event is temporal sequence evidence; it is not proof that the earlier event caused that action.

### Q Evolution

Shows selected states/action values and recorded Q before/after updates. Use the state selector and jump-to-evidence actions to inspect a specific update. If the historical source lacks future-value fields, the Q update check is limited to the recorded values.

## 11. Real Results dashboards

Use **Results filters** at the top of **Real Results**:

- **Version / condition** selects a compatible saved experiment folder.
- **Results folder** is editable only for Custom folder and should point to a directory containing `seed_<n>` subfolders.
- **Seed** selects a training/evaluation seed.
- **Evaluation set** separates Held-out scenarios from In-distribution scenarios.
- **Compatible training seeds**, **Scenario**, **Policies to compare**, and **Policy for KPI cards** narrow the scope. The platform filters for matching topology, sensor configuration, evaluation settings, and schema where the saved manifest provides those fields.
- **Reset filters** returns dashboard selection controls to their starting values.

The four tabs are **Performance Overview**, **Learning Evidence**, **Defense Impact**, and **Policy Comparisons**. They report saved evaluation and event data. KPI denominators, selected sources, compatibility notes, and explanatory captions accompany charts. Expand **Advanced Evidence** to inspect source rows/values. Some tables provide download buttons for selected evidence. A missing or incompatible source is reported instead of being filled with invented data.

The Real Results dashboard primarily loads the existing `outputs/experiments/`, `outputs/experiments_v2/`, `outputs/experiments_v3/`, and `outputs/experiments_v3_r2/` structures. The adaptive comparison's saved event stream is available as a Timeline source; its arm aggregate is documented in [`AAE_POSTER_RESULTS_AND_CAPTIONS.md`](AAE_POSTER_RESULTS_AND_CAPTIONS.md) and curated in [`poster_assets/data/`](../poster_assets/data/). Do not pool the adaptive comparison with older results as if they were one experiment.

## 12. Method & Limitations

This page explains rewards, scenarios and sensor settings, training/evaluation distinctions, reproducibility commands, and saved/legacy output folders. The Q-Learning Lab is an interactive teaching calculator: it lets the reader enter reward, alpha, gamma, terminal flag, and next-state value, then shows the math. It is not a recorded experiment. The page also contains a recorded-update panel and saved Q-table evidence. Its illustrative walkthrough is hand-authored and labelled **ILLUSTRATIVE**; use an actual Replay source for experimental evidence.

## 13. Exported outputs

- A user-saved live run creates `outputs/runs/<run_id>/run.json` and `events.json`.
- Training creates a new versioned training folder containing its Q table, configuration, and results/events.
- Experiment scripts write versioned summaries, decision logs, events, Q tables, manifests, and plots under their configured output directory.
- Real Results may offer downloads for the selected evidence table.
- Poster deliverables are independent PNG/SVG figures plus source CSV/JSON extracts in `poster_assets/`; they are not application screenshots.

The poster figure PNGs are 320 DPI. The browser review available in this run rendered the platform but did not provide a direct local image-file export path through the browser-control tool. Therefore no genuine app screenshots are included in `poster_assets/screenshots/`; the manual does not embed recreated UI images.

## 14. Troubleshooting

| Symptom | Check |
|---|---|
| Browser cannot open the app | Confirm Streamlit is still running in the terminal and open the exact local URL printed there. |
| No compatible Q table appears | Check the selected topology, Sensor C condition, and feedback mode; these must match the saved table metadata. Or choose Adaptive Replanning, Random, or Fixed. |
| Adaptive Replanning is disabled | Set **Learning feedback** to **Full defense feedback**. |
| Simulation shows no map/events yet | Press **Play** or **Next** to let the live stream produce its first event. |
| A live run disappears after refresh | Unsaved session runs are temporary. Save the completed run to `outputs/runs/` before refreshing. |
| Timeline lacks sensor/Q fields | The selected historical CSV does not contain them. Choose a direct `events.json` source when those fields are needed; missing evidence is not reconstructed. |
| Real Results says there are no folders/rows | Confirm that the selected folder has `seed_<n>` subfolders and a compatible results manifest/schema. Use the folder named by the source caption. |
| Theme choice seems lost | Confirm the URL contains the desired `?theme=light` or `?theme=dark`; the theme is session-scoped. |
| Older output has incompatible states | Legacy Q tables without the scenario state key are rejected. Use a compatible current training table rather than editing the historical file. |

## 15. Demonstration walkthrough: saved adaptive seed 123

This walkthrough opens the **already saved** adaptive experiment. It does not start or overwrite an experiment.

1. Start the app with `streamlit run app.py`; open the local address and click **Explore Platform**.
2. In the sidebar, click **Timeline & Analysis**.
3. Open the **Recorded run** selector and choose **Adaptive replanning v1 · seed 123 · a_strong_b_weak**. This source is read directly from `outputs/experiments_aae_adaptive_replanning_v1/seed_123/a_strong_b_weak/adaptive_replanning_full/events.json`.
4. Choose **Attempt 1** and the **Attack Replay** workspace. Read the attempt denominator and selected-source badge before describing the run.
5. Use **Next** or the timeline markers to inspect the move from `file_server` to `internal_server`. The event records `BLOCKED`; the node remains `file_server`, and the attempted target is not drawn as entered.
6. Select the Q-update event for that decision. The recorded Q value for the attempted action changes from 3.429807750367398 to 3.631826975292074 after reward −5. The update target is approximately 5.45 because the retained-state future Q is approximately 11.0.
7. Select the following **route_replanned** event. It lists `file_server → internal_server` under blocked edges avoided and labels the route-change cause `temporary_block_avoidance`.
8. Select the next **action_selected** event. The actual next action is `file_server → database` under the replanned continuation.
9. Continue to the final event. `attempt_terminated` and `attempt_end` show database reached, five decisions, one blocked transition, and total reward +7.
10. Open **Path Analysis** to compare the allowed route against the blocked branch, or **Q Evolution** to inspect recorded value changes. Return to **Attack Replay** to continue walking through the same event sequence.

Poster-ready independent figures for this saved demonstration are [Figure 3](../poster_assets/figures/fig03_seed123_attempt1_trace.png) and [Figure 4](../poster_assets/figures/fig04_seed123_q_update.png). They are data visualizations, not screenshots of the platform.
