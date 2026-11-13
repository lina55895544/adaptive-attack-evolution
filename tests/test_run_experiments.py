"""The experiment pipeline writes the expected layout and a valid manifest."""

import csv
import json
import hashlib
import importlib
import sys

import pytest

from src.run_experiments import run_seed


@pytest.fixture(scope="module")
def tiny_run(tmp_path_factory):
    root = tmp_path_factory.mktemp("experiments")
    seed_dir = run_seed(
        7,
        root,
        episodes=6,
        eval_episodes=3,
        attack_attempts=3,
        max_steps=10,
    )
    return seed_dir


def test_expected_files_exist(tiny_run):
    expected = [
        "training_scenario_aware/q_table.json",
        "training_scenario_aware/training_results.csv",
        "training_scenario_aware/event_log.json",
        "training_scenario_aware/events.json",
        "training_scenario_aware/run_config.json",
        "training_scenario_agnostic/q_table.json",
        "attack_evolution/a_strong_b_weak/attempt_log.csv",
        "attack_evolution/a_strong_b_weak/attempt_summary.csv",
        "attack_evolution/a_strong_b_weak/q_table_evolved.json",
        "attack_evolution/b_strong_a_weak/attempt_log.csv",
        "evaluation_held_out/evaluation_results.csv",
        "evaluation_in_distribution/evaluation_results.csv",
        "manifest.json",
    ]
    for relative in expected:
        assert (tiny_run / relative).is_file(), relative


def test_manifest_hashes_match_files(tiny_run):
    manifest = json.loads((tiny_run / "manifest.json").read_text(encoding="utf-8"))

    assert manifest["seed"] == 7
    assert manifest["config"]["training_episodes"] == 6
    assert manifest["config"]["evaluation_seed"] == 7

    for relative, digest in manifest["files"].items():
        actual = hashlib.sha256((tiny_run / relative).read_bytes()).hexdigest()
        assert actual == digest, relative


def test_v2_experiment_emits_ordered_phase_events(tiny_run):
    events = json.loads((tiny_run / "training_scenario_aware/events.json").read_text(encoding="utf-8"))
    assert [e["sequence_number"] for e in events] == list(range(len(events)))
    assert all(e["event_schema_version"] == 2 for e in events)
    assert all(e["schema_version"] == 2 for e in events)
    assert all(isinstance(e["phase_order"], int) for e in events)
    decisions = [e for e in events if e["event_type"] == "decision_made"]
    assert decisions
    for decision in decisions:
        linked = [e for e in events if e.get("decision_id") == decision["decision_id"]]
        assert [e["event_type"] for e in linked] == ["decision_made", "defense_responded", "q_updated"]
        response, update = linked[1:]
        assert decision["sequence_number"] < response["sequence_number"] < update["sequence_number"]
        assert "outcome" not in decision
        assert response["effective_detection_probability"] >= 0
        assert response["effective_blocking_probability"] >= 0
        if response["outcome"] == "BLOCKED":
            assert response["current_node_after"] == decision["from_node"]
            assert response["entered_node"] is None


def test_evaluation_has_held_out_and_control_rows(tiny_run):
    with (tiny_run / "evaluation_held_out" / "evaluation_results.csv").open(
        encoding="utf-8", newline=""
    ) as file:
        held_out = list(csv.DictReader(file))
    with (tiny_run / "evaluation_in_distribution" / "evaluation_results.csv").open(
        encoding="utf-8", newline=""
    ) as file:
        control = list(csv.DictReader(file))

    assert {row["scenario"] for row in held_out} == {
        "a_very_strong", "b_very_strong", "weak_both", "tightening",
    }
    assert {row["scenario"] for row in control} == {
        "a_strong_b_weak", "b_strong_a_weak", "balanced",
    }
    assert {row["policy"] for row in held_out} == {
        "Q-learning", "Q-learning (agnostic)", "Random", "Fixed",
    }
    assert all(row["episodes"] == "3" and row["seed"] == "7" for row in held_out)


def test_same_seed_reproduces_training_table(tmp_path):
    first = run_seed(5, tmp_path / "a", episodes=6, eval_episodes=2,
                     attack_attempts=2, max_steps=10)
    second = run_seed(5, tmp_path / "b", episodes=6, eval_episodes=2,
                      attack_attempts=2, max_steps=10)

    assert (first / "training_scenario_aware/q_table.json").read_bytes() == (
        second / "training_scenario_aware/q_table.json"
    ).read_bytes()


def test_importing_modules_does_not_run_experiments(tmp_path, monkeypatch):
    """Importing a script must not write outputs or start a run."""
    monkeypatch.chdir(tmp_path)
    modules = [
        "src.check_q_values",
        "src.compare_training_scenarios",
        "src.plot_attack_evolution",
        "src.plot_unseen_results",
        "src.plot_evaluation",
        "src.plot_attack_timeline",
        "src.attack_evolution",
        "src.training",
        "src.evaluate_agent",
        "src.run_experiments",
        "src.session",
        "src.strategy",
        "src.timeline",
        "src.trace",
        "src.rewards",
    ]
    for name in modules:
        sys.modules.pop(name, None)
        importlib.import_module(name)

    assert list(tmp_path.iterdir()) == []
