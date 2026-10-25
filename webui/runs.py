"""Saved live runs and the map view derived from recorded events.

A saved run is a folder ``outputs/runs/<run_id>/`` with:

* ``run.json``: scenario, policy, seed, max steps, learning flag, source table
  hash, summary counts and the strategy-change analysis.
* ``events.json``: every recorded event, in ``event_index`` order.

Runs are written only when the analyst presses Save. Nothing is saved
automatically. Experiment outputs under ``outputs/experiments`` are never
written here.
"""

import hashlib
import json
import re
import time
from pathlib import Path

from src.strategy import analyse_strategy
from src.timeline import attempt_path, sensor_for
from src.network_model import build_network


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RUNS_DIR = PROJECT_ROOT / "outputs" / "runs"

_SAFE = re.compile(r"[^A-Za-z0-9_-]+")


def new_run_id(label="run"):
    stamp = time.strftime("%Y%m%d-%H%M%S")
    digest = hashlib.sha256(f"{label}{time.time_ns()}".encode()).hexdigest()[:6]
    return _SAFE.sub("-", f"{label}-{stamp}-{digest}")


def sha256_of(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as file:
        for block in iter(lambda: file.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


def summarize(events):
    """Counts shown next to a run. All numbers come from the recorded events."""
    decisions = [e for e in events if e["event_type"] == "decision"]
    ends = [e for e in events if e["event_type"] == "attempt_end"]
    outcomes = {"NOT_DETECTED": 0, "DETECTED": 0, "BLOCKED": 0}
    for event in decisions:
        outcomes[event["outcome"]] = outcomes.get(event["outcome"], 0) + 1
    return {
        "attempts": len(ends),
        "decisions": len(decisions),
        "reached_database": sum(1 for e in ends if e["reached_database"]),
        "blocked_attempts": sum(1 for e in ends if e["terminal_reason"] == "blocked"),
        "outcomes": outcomes,
        "total_reward": round(sum(e["reward"] for e in decisions), 6),
    }


def save_run(session, config, root=RUNS_DIR, source_table=None):
    """Write a run to ``root/<run_id>``. Returns the folder path."""
    run_id = session.run_id
    folder = Path(root) / run_id
    folder.mkdir(parents=True, exist_ok=False)

    record = {
        "run_id": run_id,
        "scenario": session.scenario,
        "policy": session.policy,
        "learning": session.learning,
        "seed": session.seed,
        "max_steps": session.max_steps,
        "attempts": len(session.summaries),
        "config": config,
        "summary": summarize(session.events),
        "strategy": analyse_strategy(session.events),
        "source_table": str(source_table) if source_table else None,
        "source_table_sha256": sha256_of(source_table) if source_table else None,
        "goal": "database",
    }
    with (folder / "run.json").open("w", encoding="utf-8") as file:
        json.dump(record, file, indent=2)
    with (folder / "events.json").open("w", encoding="utf-8") as file:
        json.dump(session.events, file, indent=2)
    return folder


def list_runs(root=RUNS_DIR):
    """Saved runs, newest first. Folders without a readable run.json are skipped."""
    root = Path(root)
    if not root.is_dir():
        return []
    runs = []
    for folder in root.iterdir():
        meta = folder / "run.json"
        if meta.is_file():
            try:
                with meta.open("r", encoding="utf-8") as file:
                    runs.append((folder.name, json.load(file), folder))
            except (OSError, ValueError):
                continue
    return sorted(runs, key=lambda item: item[0], reverse=True)


def load_run_events(folder):
    with (Path(folder) / "events.json").open("r", encoding="utf-8") as file:
        return json.load(file)


def map_view(events, attempt, event_index=None, scenario=None, changes=None):
    """Everything the map needs for one attempt at one recorded event.

    * ``route``: nodes reached in the attempt up to the selected event
    * ``selected_edge``: the transition of the selected event
    * ``strategy_edge`` / ``tie_edge``: the selected decision, when it is a
      recorded preferred-action change or a random tie-break
    * ``previous_routes``: routes of earlier attempts, faintly drawn
    * ``alerts``: sensors with a recorded DETECTED or BLOCKED event so far
    * ``observed``: per-node counts of recorded transitions into that node

    ``changes`` may be passed in when the caller already analysed the events
    (``analyse_strategy(events[:index+1])["changes"]``); otherwise it is computed
    once for the prefix up to ``event_index``.
    """
    graph = build_network()
    if event_index is None:
        event_index = max(e["event_index"] for e in events)

    nodes, blocked_at, decisions = attempt_path(events, attempt, event_index)
    selected = None
    current = nodes[-1]
    reached = False
    selected_kind = None
    if decisions:
        last = decisions[-1]
        selected = (last["from_node"], last["to_node"])
        selected_kind = last["outcome"]
        current = last["from_node"] if not last["transition_allowed"] else last["to_node"]
        if last["transition_allowed"] and last["to_node"] == "database":
            reached = True

    # Routes of earlier attempts, in one pass over the events.
    routes_by_attempt = {}
    for e in events:
        if e["event_type"] == "decision" and e["attempt"] < attempt:
            route_so_far = routes_by_attempt.setdefault(e["attempt"], ["attacker"])
            if e["transition_allowed"]:
                route_so_far.append(e["to_node"])
    previous_routes = [routes_by_attempt[k] for k in sorted(routes_by_attempt)]

    if scenario is None:
        scenario = next((e.get("scenario") for e in events if e.get("scenario")), None)

    strategy_edge = tie_edge = None
    if decisions:
        if changes is None:
            changes = analyse_strategy(events[: event_index + 1])["changes"]
        change_here = next(
            (c for c in changes if c["event_index"] == decisions[-1]["event_index"]), None
        )
        if change_here is not None:
            edge = (decisions[-1]["from_node"], decisions[-1]["to_node"])
            if change_here["kind"] == "preferred_action_changed":
                strategy_edge = edge
            elif change_here["kind"] == "tie_break_change":
                tie_edge = edge

    observed = {}
    alerts = set()
    for event in events:
        if event["event_type"] != "decision" or event["event_index"] > event_index:
            continue
        target = event["to_node"]
        entry = observed.setdefault(target, {"attempts": 0, "detected": 0, "blocked": 0})
        entry["attempts"] += 1
        if event["outcome"] in ("DETECTED", "BLOCKED"):
            entry["detected"] += 1
            if sensor_for(graph, target):
                alerts.add(target)
        if event["outcome"] == "BLOCKED":
            entry["blocked"] += 1

    return {
        "scenario": scenario,
        "route": nodes,
        "blocked_at": blocked_at,
        "selected_edge": selected,
        "selected_kind": selected_kind,
        "current": current,
        "reached_database": reached,
        "previous_routes": previous_routes,
        "strategy_edge": strategy_edge,
        "tie_edge": tie_edge,
        "alerts": sorted(alerts),
        "observed": observed,
        "decisions": decisions,
    }
