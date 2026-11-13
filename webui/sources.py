"""Choose an event source for the map, timeline and analysis pages.

Two kinds of source produce the same event list:

* ``run``: a saved live run in ``outputs/runs`` (RECORDED RUN). Its events
  were written by the engine.
* ``historical``: an attack-evolution attempt log in ``outputs/experiments``
  (HISTORICAL RESULTS). Events are rebuilt from the CSV rows.

Both are recorded data. Neither is re-simulated.
"""

import json
from pathlib import Path

import pandas as pd

from src.timeline import events_from_attempt_log
from webui import data
from webui.runs import list_runs, load_run_events


def _read_json(path):
    try:
        with Path(path).open("r", encoding="utf-8") as file:
            return json.load(file)
    except (OSError, ValueError):
        return None


def source_options(results_root=None, session_runs=()):
    """List of source descriptors, saved runs first, then recorded experiments."""
    options = []
    for record in session_runs:
        view = record.get("view", {})
        run_id = record.get("run_id") or view.get("run_id")
        if not run_id or not view.get("events"):
            continue
        config = view.get("config", {})
        current = bool(record.get("is_current"))
        status = "completed" if view.get("done") else "in progress · temporary snapshot"
        started = str(view.get("started_at") or config.get("started_at") or "session time")
        options.append({
            "kind": "session",
            "key": f"session:{run_id}",
            "label": (
                f"{'Current Simulation Run' if current else 'Session run'} · {status} · "
                f"{config.get('policy', 'policy')} · {config.get('scenario', view.get('scenario', 'scenario'))} · "
                f"seed {config.get('seed', '—')} · {started} · {run_id}"
            ),
            "scenario": config.get("scenario", view.get("scenario")),
            "badge": "CURRENT SIMULATION RUN" if current else "TEMPORARY SESSION RUN",
            "run_id": run_id,
            "view": view,
            "status": status,
        })
    for name, meta, folder in list_runs():
        options.append({
            "kind": "run",
            "key": f"run:{name}",
            "label": f"Saved run · {name}",
            "scenario": meta["scenario"],
            "badge": "RECORDED RUN",
            "folder": folder,
        })

    roots = [Path(results_root)] if results_root else [
        data.DEFAULT_RESULTS_DIR,
        data.PROJECT_ROOT / "outputs" / "experiments_v2",
        *(data.PROJECT_ROOT / "outputs" / "experiments_v3" / name for name in (
            "sensor_c_off", "sensor_c_low", "sensor_c_medium", "sensor_c_high"
        )),
        *(data.PROJECT_ROOT / "outputs" / "experiments_v3_r2" / name for name in (
            "sensor_c_off", "sensor_c_low", "sensor_c_medium", "sensor_c_high"
        )),
    ]
    for root in roots:
        version_label = ("v3 r2 · " + root.name.replace("sensor_c_", "Sensor C ")
                         if root.parent.name == "experiments_v3_r2" else
                         "v3 · " + root.name.replace("sensor_c_", "Sensor C ")
                         if root.parent.name == "experiments_v3" else
                         "v2" if root.name.endswith("_v2") else "historical")
        for seed, seed_dir in data.discover_seed_dirs(root):
            for scenario in data.attack_scenarios(seed_dir):
                log_path = seed_dir / "attack_evolution" / scenario / "attempt_log.csv"
                if log_path.is_file():
                    options.append({
                        "kind": "historical",
                        "key": f"hist:{version_label}:{seed}:{scenario}",
                        "label": f"{version_label} experiment · seed {seed} · {scenario}",
                        "scenario": scenario,
                        "badge": ("VERSION 3 RESULTS" if version_label.startswith("v3") else
                                  "VERSION 2 RESULTS" if version_label == "v2" else
                                  "HISTORICAL RESULTS"),
                        "folder": seed_dir / "attack_evolution" / scenario,
                    })
    # Adaptive replanning stores each policy arm below
    # seed/scenario/policy/events.json. Read the full-learning arm as a
    # recorded event source; do not rebuild or rerun its decisions.
    if results_root is None:
        adaptive_root = data.PROJECT_ROOT / "outputs" / "experiments_aae_adaptive_replanning_v1"
        for seed, seed_dir in data.discover_seed_dirs(adaptive_root):
            for scenario_dir in sorted(path for path in seed_dir.iterdir() if path.is_dir()):
                folder = scenario_dir / "adaptive_replanning_full"
                config = _read_json(folder / "run_config.json") or {}
                if not (folder / "events.json").is_file():
                    continue
                options.append({
                    "kind": "adaptive_recorded",
                    "key": f"adaptive:aae_v3_r2_adaptive_replanning_v1:{seed}:{scenario_dir.name}",
                    "label": (f"Adaptive replanning v1 · seed {seed} · "
                              f"{scenario_dir.name}"),
                    "scenario": config.get("scenario_name", scenario_dir.name),
                    "badge": "ADAPTIVE REPLANNING V1",
                    "folder": folder,
                })
    return options


def load_source(option):
    """Return {events, scenario, config, badge, note} or raise ValueError."""
    if option["kind"] == "session":
        view = option["view"]
        config = dict(view.get("config", {}))
        in_progress = not bool(view.get("done"))
        return {
            "events": list(view.get("events", [])),
            "scenario": option["scenario"],
            "config": {
                **config,
                "run_id": option["run_id"],
                "session_only": True,
                "session_status": "in_progress" if in_progress else "completed",
                "adaptive_replanning": bool(config.get("adaptive_replanning", False)),
            },
            "badge": option["badge"],
            "note": (
                "Temporary snapshot from this Streamlit session; only events recorded so far are shown."
                if in_progress else
                "Completed run retained temporarily in this Streamlit session; it is not saved to disk."
            ),
        }
    if option["kind"] == "run":
        folder = Path(option["folder"])
        meta = _read_json(folder / "run.json") or {}
        events = load_run_events(folder)
        return {
            "events": events,
            "scenario": option["scenario"],
            "config": {
                "scenario": option["scenario"],
                "learning": bool(meta.get("learning")),
                "policy": meta.get("policy"),
                "seed": meta.get("seed"),
                "topology_id": meta.get("topology_id", "aae_v1"),
                "sensor_c_enabled": meta.get("sensor_c_enabled", False),
                "sensor_c_detect_prob": meta.get("config", {}).get("sensor_c_detect_prob"),
                "sensor_c_block_prob": meta.get("config", {}).get("sensor_c_block_prob"),
            },
            "badge": option["badge"],
            "note": (
                "Replayed from the events file written by the engine. "
                f"Policy: {meta.get('policy')}; learning {'on' if meta.get('learning') else 'off'}."
            ),
        }

    folder = Path(option["folder"])
    event_file = folder / "events.json"
    run_config = _read_json(folder / "run_config.json") or {}
    if event_file.is_file():
        events = _read_json(event_file) or []
        adaptive_source = option.get("kind") == "adaptive_recorded"
        model_variant = run_config.get("model_variant")
        return {
            "events": events,
            "scenario": option["scenario"],
            "config": {
                "scenario": option["scenario"],
                "learning": bool(run_config.get("learn", False)),
                "policy": model_variant or "trained Q-learning (experiment)",
                "model_variant": model_variant,
                "seed": run_config.get("seed"),
                "topology_id": run_config.get("topology_id", "aae_v1"),
                "sensor_c_enabled": run_config.get("sensor_c_enabled", False),
                "sensor_c_detect_prob": run_config.get("sensor_c_detect_prob"),
                "sensor_c_block_prob": run_config.get("sensor_c_block_prob"),
                "adaptive_replanning": bool(run_config.get("adaptive_replanning", False)),
                "avoid_blocked_edges": bool(run_config.get("avoid_blocked_edges", False)),
                "feedback_mode": run_config.get("feedback_mode", "full"),
            },
            "badge": option["badge"],
            "note": ("Loaded directly from the saved adaptive replanning event log."
                     if adaptive_source else
                     "Loaded from the versioned event log written by the simulation engine."),
        }
    log = pd.read_csv(folder / "attempt_log.csv")
    summary_path = folder / "attempt_summary.csv"
    summary = pd.read_csv(summary_path) if summary_path.is_file() else None
    learning = bool(run_config.get("learn", False))
    events = events_from_attempt_log(
        log,
        summary,
        run_id=option["key"],
        learning=learning,
        alpha=run_config.get("alpha"),
        gamma=run_config.get("gamma"),
    )
    return {
        "events": events,
        "scenario": option["scenario"],
        "config": {
            "scenario": option["scenario"],
            "learning": learning,
            "policy": "trained Q-learning (experiment)",
            "seed": run_config.get("seed"),
            "topology_id": run_config.get("topology_id", "aae_v1"),
            "sensor_c_enabled": run_config.get("sensor_c_enabled", False),
            "sensor_c_detect_prob": run_config.get("sensor_c_detect_prob"),
            "sensor_c_block_prob": run_config.get("sensor_c_block_prob"),
        },
        "badge": option["badge"],
        "note": (
            "Rebuilt from attempt_log.csv. Fields the log does not contain (sensor IDs, "
            "future values) are left empty and are not estimated."
        ),
    }
