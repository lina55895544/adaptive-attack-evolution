

import json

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