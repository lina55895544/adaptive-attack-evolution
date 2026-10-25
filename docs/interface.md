# Platform Interface

The platform is a Streamlit application: `app.py` defines the navigation, and each
section is a page in `pages/`. Pages call the simulation engine, read recorded events or
read experiment files. The interface holds no copy of the simulation logic.

```bash
streamlit run app.py
```

## Sections

| Section | File | What it does |
|---|---|---|
| Overview | `pages/0_Overview.py` | The idea, the learning loop (conceptual), links to Simulation and Real Results. |
| Simulation | `pages/1_Simulation.py` | Configure scenario, policy, attempts, seed and step limit; run the engine; play back the live run; save it; replay saved runs. |
| Network Map | `pages/2_Network_Map.py` | The topology from `build_network()`, with the path and node states of a chosen recorded attempt and event. Legend and state definitions. |
| Timeline & Analysis | `pages/3_Timeline_Analysis.py` | Ordered event list with filters; selected-event details, map and recorded Q-update check; attempt comparison; defense analysis; strategy changes. |
| Real Results | `pages/4_Real_Results.py` | Five tabs over the historical experiment files: Path, Event Log, Defense Outcomes, Q-Values, Agent vs Baselines. |
| Method & Limitations | `pages/5_Method_Limitations.py` | Method, scenarios and sensor values, the Q-learning lab (teaching tool), the illustrative walkthrough, reproduction commands, legacy folders, limitations. |

## Sources and badges

Each view says where its data comes from.

| Badge | Meaning |
|---|---|
| LIVE ENGINE | Computed when you press Run. Not saved unless you press Save. |
| RECORDED RUN | Replayed from `outputs/runs/<run_id>/events.json`. |
| HISTORICAL RESULTS | Read from `outputs/experiments/seed_<n>/...`. |
| ILLUSTRATIVE | Hand-written walkthrough. Not a run. |
| CONCEPTUAL | Explanation or diagram. Not connected to a run. |

The Network Map and Timeline choose a source from two lists: saved runs and historical
attack-evolution logs (`webui/sources.py`).

## Playback

Playback reconstructs the recorded events in order: Restart, Back, Forward, Play/Pause,
speed, and a position slider. Playback does not re-simulate, so it cannot show a sequence
other than the one the engine recorded. A live run becomes a recorded run only when you save
it.

## Map states

Derived from the events up to the selected one (`webui/runs.map_view`):

- node: visited, current, blocked target (a BLOCKED transition went into it), destination reached
- edge: traversed, blocked, selected transition (animated only here), used by an earlier attempt, strategy change
- sensor badge: always shown on guarded nodes; coral only where a DETECTED or BLOCKED event was recorded

Clicking a node shows its role and, for guarded nodes, the configured probabilities of the
chosen scenario. Observed counts are shown only as counts from the events on the map.

## Real Results data

For the selected seed folder:

- **Path**: `attack_evolution/<scenario>/attempt_summary.csv` and `attempt_log.csv`, or the training
  event log.
- **Event Log**: `attempt_log.csv` (state, action, outcome, reward, Q before and after) and
  `training_*/event_log.json`.
- **Defense Outcomes**: counts and rates from the logs, and detection counts from
  `evaluation_held_out/evaluation_results.csv`.
- **Q-Values**: `training_*/q_table.json` and `attack_evolution/<scenario>/q_table_evolved.json`.
- **Agent vs Baselines**: `evaluation_held_out/` or `evaluation_in_distribution/`, with mean and
  standard deviation over the seed folders that have the file.

Missing, empty, malformed or incompatible files produce a message that names the command to
generate them. No value is substituted.

## Accessibility and motion

- Navigation, buttons, tabs and map nodes support the keyboard (Enter and Space on map nodes).
- The background is a CSS tile with a slow drift, disabled when the operating system requests
  reduced motion. Edge animation is also disabled under reduced motion.
- Maps scroll horizontally at narrow widths rather than overlapping labels.
