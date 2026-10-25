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


def source_options(results_root=None):
    """List of source descriptors, saved runs first, then historical logs."""
    options = []
    for name, meta, folder in list_runs():
        options.append({
            "kind": "run",
            "key": f"run:{name}",
            "label": f"Saved run · {name}",
            "scenario": meta["scenario"],
            "badge": "RECORDED RUN",
            "folder": folder,
        })

    root = Path(results_root) if results_root else data.DEFAULT_RESULTS_DIR
    for seed, seed_dir in data.discover_seed_dirs(root):
        for scenario in data.attack_scenarios(seed_dir):
            log_path = seed_dir / "attack_evolution" / scenario / "attempt_log.csv"
            if log_path.is_file():
                options.append({
                    "kind": "historical",
                    "key": f"hist:{seed}:{scenario}",
                    "label": f"Historical experiment · seed {seed} · {scenario}",
                    "scenario": scenario,
                    "badge": "HISTORICAL RESULTS",
                    "folder": seed_dir / "attack_evolution" / scenario,
                })
    return options


def load_source(option):
    """Return {events, scenario, config, badge, note} or raise ValueError."""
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
            },
            "badge": option["badge"],
            "note": (
                "Replayed from the events file written by the engine. "
                f"Policy: {meta.get('policy')}; learning {'on' if meta.get('learning') else 'off'}."
            ),
        }

    folder = Path(option["folder"])
    log = pd.read_csv(folder / "attempt_log.csv")
    summary_path = folder / "attempt_summary.csv"
    summary = pd.read_csv(summary_path) if summary_path.is_file() else None
    run_config = _read_json(folder / "run_config.json") or {}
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
        },
        "badge": option["badge"],
        "note": (
            "Rebuilt from attempt_log.csv. Fields the log does not contain (sensor IDs, "
            "future values) are left empty and are not estimated."
        ),
    }
