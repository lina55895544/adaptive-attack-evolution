"""Load and validate experiment outputs for the dashboard.

This module has no Streamlit dependency, so it can be unit-tested directly.
Every loader returns a ``Loaded`` object whose ``status`` says whether the data
is usable. Callers must show the status and message instead of substituting
values when something is missing, empty, malformed or incompatible.
"""

import json
import re
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from src.attack_evolution import DECISION_FIELDS, SUMMARY_FIELDS
from src.q_learning_agent import QLearningAgent
from src.training import EPISODE_FIELDS


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RESULTS_DIR = PROJECT_ROOT / "outputs" / "experiments"

EVALUATION_FIELDS = [
    "scenario",
    "policy",
    "episodes",
    "seed",
    "success_rate",
    "average_reward",
    "average_steps",
    "detection_count",
    "blocked_termination_rate",
]

TRAINING_EVENT_FIELDS = [
    "episode",
    "step",
    "from_node",
    "to_node",
    "outcome",
    "detected",
    "transition_allowed",
    "sensor_id",
    "reward",
    "episode_status",
    "terminal_reason",
    "scenario",
]

OUTCOMES = ["NOT_DETECTED", "DETECTED", "BLOCKED"]

TEST_SCENARIO_NAMES = ["a_very_strong", "b_very_strong", "weak_both", "tightening"]

METRIC_DEFINITIONS = {
    "success_rate": "Percent of episodes whose final node is the database.",
    "average_reward": "Mean total reward per episode (sum of per-transition rewards).",
    "average_steps": "Mean number of attempted transitions per episode.",
    "detection_count": "Number of transitions with detected = True (DETECTED or BLOCKED), summed over episodes.",
    "blocked_termination_rate": "Percent of episodes ended by a BLOCKED transition.",
}


@dataclass
class Loaded:
    """Result of reading one output file."""

    data: object
    status: str  # ok | missing | empty | malformed | incompatible
    message: str
    path: Path

    @property
    def ok(self):
        return self.status == "ok"


def load_csv(path, required=()):
    path = Path(path)
    if not path.is_file():
        return Loaded(None, "missing", f"File not found: {path}", path)

    try:
        frame = pd.read_csv(path)
    except pd.errors.EmptyDataError:
        return Loaded(pd.DataFrame(), "empty", "File is empty.", path)
    except (pd.errors.ParserError, UnicodeDecodeError, OSError) as error:
        return Loaded(None, "malformed", f"Could not parse CSV: {error}", path)

    missing = [column for column in required if column not in frame.columns]
    if missing:
        return Loaded(
            frame,
            "incompatible",
            "Missing columns (file produced by an older version?): "
            + ", ".join(missing),
            path,
        )

    if frame.empty:
        return Loaded(frame, "empty", "File has a header but no rows.", path)

    return Loaded(frame, "ok", "", path)


def load_json_list(path):
    path = Path(path)
    if not path.is_file():
        return Loaded(None, "missing", f"File not found: {path}", path)

    try:
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except (OSError, ValueError) as error:
        return Loaded(None, "malformed", f"Could not read JSON: {error}", path)

    if not isinstance(data, list):
        return Loaded(None, "malformed", "Expected a JSON list.", path)

    if not data:
        return Loaded(data, "empty", "The JSON list is empty.", path)

    return Loaded(data, "ok", "", path)


def load_json_dict(path):
    path = Path(path)
    if not path.is_file():
        return Loaded(None, "missing", f"File not found: {path}", path)

    try:
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except (OSError, ValueError) as error:
        return Loaded(None, "malformed", f"Could not read JSON: {error}", path)

    if not isinstance(data, dict):
        return Loaded(None, "malformed", "Expected a JSON object.", path)

    return Loaded(data, "ok", "", path)


def load_q_table(path, scenario_aware=True):
    """Load a Q-table into a DataFrame, one row per (state, action).

    Legacy tables without the scenario field are reported as ``incompatible``
    with the reason, never silently converted.
    """
    path = Path(path)
    if not path.is_file():
        return Loaded(None, "missing", f"File not found: {path}", path)

    agent = QLearningAgent(scenario_aware=scenario_aware)
    try:
        agent.load(path)
    except ValueError as error:
        return Loaded(None, "incompatible", str(error), path)
    except (OSError, KeyError, TypeError, json.JSONDecodeError) as error:
        return Loaded(None, "malformed", f"Could not read Q-table: {error}", path)

    if not agent.q_table:
        return Loaded(pd.DataFrame(), "empty", "Q-table has no entries.", path)

    frame = pd.DataFrame([
        {
            "scenario": state[0],
            "node": state[1],
            "previous_outcome": state[2],
            "steps": state[3],
            "action": action,
            "q_value": value,
        }
        for (state, action), value in sorted(
            agent.q_table.items(), key=lambda item: repr(item[0])
        )
    ])
    return Loaded(frame, "ok", "", path)


def discover_seed_dirs(root):
    """Return [(seed, path)] for ``seed_<n>`` folders under root, sorted by seed."""
    root = Path(root)
    if not root.is_dir():
        return []

    found = []
    for child in root.iterdir():
        match = re.fullmatch(r"seed_(\d+)", child.name)
        if child.is_dir() and match:
            found.append((int(match.group(1)), child))

    return sorted(found)


def read_manifest(seed_dir):
    return load_json_dict(Path(seed_dir) / "manifest.json")


def attack_scenarios(seed_dir):
    """Scenario folders available under attack_evolution/ for one seed."""
    folder = Path(seed_dir) / "attack_evolution"
    if not folder.is_dir():
        return []
    return sorted(child.name for child in folder.iterdir() if child.is_dir())


def load_attack_run(seed_dir, scenario):
    """Load attempt_log, attempt_summary and evolved table for one scenario."""
    folder = Path(seed_dir) / "attack_evolution" / scenario
    return {
        "log": load_csv(folder / "attempt_log.csv", DECISION_FIELDS),
        "summary": load_csv(folder / "attempt_summary.csv", SUMMARY_FIELDS),
        "evolved": load_q_table(folder / "q_table_evolved.json"),
        "folder": folder,
    }


def load_training_run(seed_dir, variant):
    """variant: 'training_scenario_aware' or 'training_scenario_agnostic'."""
    folder = Path(seed_dir) / variant
    return {
        "results": load_csv(folder / "training_results.csv", EPISODE_FIELDS),
        "events": load_json_list(folder / "event_log.json"),
        "q_table": load_q_table(
            folder / "q_table.json",
            scenario_aware=variant == "training_scenario_aware",
        ),
        "folder": folder,
    }


def load_evaluation(seed_dir, variant="evaluation_held_out"):
    return load_csv(
        Path(seed_dir) / variant / "evaluation_results.csv",
        EVALUATION_FIELDS,
    )


def nodes_from_transitions(rows):
    """Walk allowed transitions from the attacker node.

    ``rows`` is an iterable of dicts with from_node, to_node and
    transition_allowed (bool or 'True'/'False'). Returns the visited nodes and
    the node a BLOCKED transition was attempted into (or None).
    """
    nodes = ["attacker"]
    blocked_at = None
    for row in rows:
        allowed = row["transition_allowed"]
        if isinstance(allowed, str):
            allowed = allowed.strip().lower() == "true"
        if allowed:
            nodes.append(row["to_node"])
        else:
            blocked_at = row["to_node"]
    return nodes, blocked_at


def outcome_table(outcomes):
    """Counts and percentages for the three defense outcomes (zeros included)."""
    series = pd.Series(list(outcomes), dtype="object")
    total = int(len(series))
    rows = []
    for outcome in OUTCOMES:
        count = int((series == outcome).sum())
        rows.append({
            "outcome": outcome,
            "count": count,
            "rate_percent": (count / total * 100) if total else 0.0,
        })
    return pd.DataFrame(rows)


def aggregate_across_seeds(frames_by_seed):
    """Mean and standard deviation of each metric over seeds.

    ``frames_by_seed`` maps seed -> evaluation DataFrame. Returns a frame with
    one row per (scenario, policy), or an empty frame if there is no input.
    """
    frames = []
    for seed, frame in frames_by_seed.items():
        if frame is None or frame.empty:
            continue
        copy = frame.copy()
        copy["train_seed"] = seed
        frames.append(copy)

    if not frames:
        return pd.DataFrame()

    combined = pd.concat(frames, ignore_index=True)
    metrics = [m for m in METRIC_DEFINITIONS if m in combined.columns]
    grouped = combined.groupby(["scenario", "policy"])[metrics]
    summary = grouped.agg(["mean", "std"])
    summary.columns = [f"{metric}_{stat}" for metric, stat in summary.columns]
    summary = summary.reset_index()
    summary["n_seeds"] = (
        combined.groupby(["scenario", "policy"])["train_seed"].nunique().values
    )
    return summary
