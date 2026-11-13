

import json

import pytest

from src.q_learning_agent import ANY_SCENARIO
from src.scenarios import TRAIN_SCENARIOS
from src.training import train_agent


def test_train_agent_creates_output_files(tmp_path):
    train_agent(
        episodes=3,
        max_steps=5,
        seed=42,
        output_dir=str(tmp_path),
    )

    assert (tmp_path / "training_results.csv").exists()
    assert (tmp_path / "event_log.json").exists()
    assert (tmp_path / "q_table.json").exists()
    assert (tmp_path / "run_config.json").exists()


def test_training_progress_callback_reports_completed_episodes(tmp_path):
    progress = []
    train_agent(episodes=3, max_steps=3, seed=9, output_dir=str(tmp_path),
                progress_callback=lambda episode, total, result:
                progress.append((episode, total, result["scenario"])))

    assert [row[:2] for row in progress] == [(1, 3), (2, 3), (3, 3)]
    assert all(row[2] in TRAIN_SCENARIOS for row in progress)


def test_training_results_have_expected_columns(tmp_path):
    train_agent(
        episodes=2,
        max_steps=5,
        seed=42,
        output_dir=str(tmp_path),
    )

    with (tmp_path / "training_results.csv").open(
        newline="", encoding="utf-8"
    ) as file:
        header = file.readline().strip().split(",")

    assert "episode" in header
    assert "total_reward" in header
    assert "epsilon" in header
    assert "scenario" in header
    assert "terminal_reason" in header


def test_event_log_is_valid_json(tmp_path):
    train_agent(
        episodes=2,
        max_steps=5,
        seed=42,
        output_dir=str(tmp_path),
    )

    with (tmp_path / "event_log.json").open(
        encoding="utf-8"
    ) as file:
        events = json.load(file)

    assert isinstance(events, list)
    assert events
    assert {"episode", "scenario", "reward", "outcome"} <= set(events[0])


def test_episodes_cycle_through_training_scenarios(tmp_path):
    _, results = train_agent(
        episodes=6,
        max_steps=5,
        seed=42,
        output_dir=str(tmp_path),
    )

    names = list(TRAIN_SCENARIOS)
    assert [r["scenario"] for r in results] == [
        names[i % len(names)] for i in range(6)
    ]


def test_single_scenario_training_uses_only_that_scenario(tmp_path):
    _, results = train_agent(
        episodes=3,
        max_steps=5,
        seed=42,
        output_dir=str(tmp_path),
        scenario_name="balanced",
    )

    assert {r["scenario"] for r in results} == {"balanced"}


def test_training_is_reproducible_for_same_seed(tmp_path):
    first = tmp_path / "first"
    second = tmp_path / "second"

    agent_a, results_a = train_agent(
        episodes=30, max_steps=10, seed=7, output_dir=str(first),
    )
    agent_b, results_b = train_agent(
        episodes=30, max_steps=10, seed=7, output_dir=str(second),
    )

    assert agent_a.q_table == agent_b.q_table
    assert results_a == results_b


def test_scenario_agnostic_training_uses_shared_keys(tmp_path):
    agent, _ = train_agent(
        episodes=6,
        max_steps=10,
        seed=42,
        output_dir=str(tmp_path),
        scenario_aware=False,
    )

    assert agent.q_table
    assert {key[0][0] for key in agent.q_table} == {ANY_SCENARIO}


def test_run_config_records_training_settings(tmp_path):
    train_agent(
        episodes=4,
        max_steps=6,
        seed=11,
        output_dir=str(tmp_path),
    )

    config = json.loads((tmp_path / "run_config.json").read_text("utf-8"))

    assert config["episodes"] == 4
    assert config["max_steps"] == 6
    assert config["seed"] == 11
    assert config["scenario_aware"] is True


@pytest.mark.parametrize(
    "kwargs",
    [
        {"episodes": 0},
        {"max_steps": 0},
        {"scenario_name": "does_not_exist"},
    ],
)
def test_invalid_training_arguments_are_rejected(tmp_path, kwargs):
    arguments = {"episodes": 1, "max_steps": 5, "output_dir": str(tmp_path)}
    arguments.update(kwargs)

    with pytest.raises(ValueError):
        train_agent(**arguments)
