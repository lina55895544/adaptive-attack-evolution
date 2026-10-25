import csv
import hashlib
import json
from pathlib import Path

import pytest

import src.attack_evolution as attack_evolution
import src.session as session
from src.attack_evolution import run_attack_evolution
from src.defense_model import DefenseOutcome, evaluate_event
from src.q_learning_agent import QLearningAgent
from src.simulation_environment import SimulationEnvironment


SCENARIO = "a_strong_b_weak"
ROUTE_STATE = (SCENARIO, "web_server", "NOT_DETECTED", 2)
SOURCE_Q_TABLE = Path("outputs/training_multiscenario/q_table.json")


def write_q_table(path, values):
    """Write a small Q-table: values maps (state, action) -> Q-value."""
    data = [
        {"state": list(state), "action": action, "value": value}
        for (state, action), value in values.items()
    ]
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def file_sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_csv(path):
    with Path(path).open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def forced_block_env(blocked_sensor):
    """Environment whose defense always blocks transitions guarded by one sensor."""

    class ForcedBlockEnvironment(SimulationEnvironment):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            original_decide = self.defense.decide

            def decide(sensor_id=None):
                if sensor_id == blocked_sensor:
                    return evaluate_event(DefenseOutcome.BLOCKED, sensor_id)
                return original_decide(sensor_id)

            self.defense.decide = decide

    return ForcedBlockEnvironment


def test_q_value_decreases_after_negative_reward():
    agent = QLearningAgent(seed=42)
    state = ROUTE_STATE
    actions = ["internal_server", "server_b"]

    agent.update(state, "server_b", 2.0, state, actions, done=False)
    q_after_success = agent.get_q_values(state, actions)["server_b"]

    agent.update(state, "server_b", -10.0, state, actions, done=False)
    q_after_block = agent.get_q_values(state, actions)["server_b"]

    assert q_after_block < q_after_success


def test_initial_decision_uses_trained_values_for_same_state(tmp_path):
    # Trained values exist for the route state the simulation actually
    # produces at web_server. The route is chosen from these values.
    q_path = write_q_table(
        tmp_path / "q.json",
        {
            (ROUTE_STATE, "server_b"): 9.0,
            (ROUTE_STATE, "internal_server"): 2.0,
        },
    )

    records = run_attack_evolution(
        scenario_name=SCENARIO,
        attempts=1,
        seed=42,
        q_table_path=str(q_path),
        output_dir=str(tmp_path / "out"),
        learn=False,
    )

    route = [r for r in records if r["from_node"] == "web_server"]
    assert len(route) == 1
    assert route[0]["to_node"] == "server_b"
    assert route[0]["selected_q_before"] == pytest.approx(9.0)


def test_blocked_route_terminates_attempt(tmp_path, monkeypatch):
    monkeypatch.setattr(
        session,
        "SimulationEnvironment",
        forced_block_env("Sensor B"),
    )
    q_path = write_q_table(
        tmp_path / "q.json",
        {
            (ROUTE_STATE, "server_b"): 9.0,
            (ROUTE_STATE, "internal_server"): 2.0,
        },
    )

    records = run_attack_evolution(
        scenario_name=SCENARIO,
        attempts=1,
        seed=42,
        q_table_path=str(q_path),
        output_dir=str(tmp_path / "out"),
    )

    last = records[-1]
    assert last["outcome"] == "BLOCKED"
    assert last["episode_status"] == "terminated"
    assert last["terminal_reason"] == "blocked"
    assert last["transition_allowed"] is False

    # The blocked destination is never entered, so no later decisions exist.
    assert all(r["from_node"] != "server_b" for r in records)
    assert all(r["to_node"] != "database" for r in records)


def test_blocked_feedback_is_learned_and_changes_next_decision(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(
        session,
        "SimulationEnvironment",
        forced_block_env("Sensor B"),
    )
    # server_b starts slightly ahead. One block (reward -5, terminal, so the
    # target is the reward alone) moves it below internal_server:
    # 2.5 + 0.1 * (-5 - 2.5) = 1.75 < 2.0
    q_path = write_q_table(
        tmp_path / "q.json",
        {
            (ROUTE_STATE, "server_b"): 2.5,
            (ROUTE_STATE, "internal_server"): 2.0,
        },
    )

    records = run_attack_evolution(
        scenario_name=SCENARIO,
        attempts=2,
        seed=42,
        q_table_path=str(q_path),
        output_dir=str(tmp_path / "out"),
    )

    route = [r for r in records if r["from_node"] == "web_server"]
    first, second = route

    assert first["to_node"] == "server_b"
    assert first["outcome"] == "BLOCKED"
    assert first["q_after"] == pytest.approx(1.75)

    # The second decision sees the blocked feedback through the updated value.
    assert second["prior_feedback"] == "BLOCKED"
    q_values = json.loads(second["q_values_before"])
    assert q_values["server_b"] == pytest.approx(1.75)
    assert q_values["internal_server"] == pytest.approx(2.0)
    assert second["to_node"] == "internal_server"


def test_repeated_blocks_keep_lowering_route_value(tmp_path, monkeypatch):
    monkeypatch.setattr(
        session,
        "SimulationEnvironment",
        forced_block_env("Sensor B"),
    )
    q_path = write_q_table(
        tmp_path / "q.json",
        {
            (ROUTE_STATE, "server_b"): 9.0,
            (ROUTE_STATE, "internal_server"): 2.0,
        },
    )

    records = run_attack_evolution(
        scenario_name=SCENARIO,
        attempts=2,
        seed=42,
        q_table_path=str(q_path),
        output_dir=str(tmp_path / "out"),
    )

    route = [r for r in records if r["from_node"] == "web_server"]

    # 9.0 -> 7.6 -> 6.34 with alpha=0.1 and reward -5 per block.
    assert route[0]["q_after"] == pytest.approx(7.6)
    assert route[1]["selected_q_before"] == pytest.approx(7.6)
    assert route[1]["q_after"] == pytest.approx(6.34)


def test_run_writes_log_summary_and_evolved_table(tmp_path):
    out_dir = tmp_path / "out"

    records = run_attack_evolution(
        scenario_name=SCENARIO,
        attempts=3,
        seed=42,
        q_table_path=str(SOURCE_Q_TABLE),
        output_dir=str(out_dir),
    )

    log_rows = read_csv(out_dir / "attempt_log.csv")
    summary_rows = read_csv(out_dir / "attempt_summary.csv")

    assert len(log_rows) == len(records)
    assert [int(r["attempt"]) for r in summary_rows] == [1, 2, 3]
    assert (out_dir / "q_table_evolved.json").is_file()
    assert (out_dir / "run_config.json").is_file()

    evolved = QLearningAgent()
    evolved.load(out_dir / "q_table_evolved.json")
    assert any(key[0][0] == SCENARIO for key in evolved.q_table)


def test_prior_feedback_chain_matches_previous_route_outcome(tmp_path):
    records = run_attack_evolution(
        scenario_name=SCENARIO,
        attempts=10,
        seed=42,
        q_table_path=str(SOURCE_Q_TABLE),
        output_dir=str(tmp_path / "out"),
    )

    route = [r for r in records if r["from_node"] == "web_server"]
    assert len(route) == 10
    assert route[0]["prior_feedback"] == "NONE"

    for previous, current in zip(route, route[1:]):
        assert current["prior_feedback"] == previous["outcome"]


def test_source_q_table_is_not_modified(tmp_path):
    before = file_sha256(SOURCE_Q_TABLE)

    run_attack_evolution(
        scenario_name=SCENARIO,
        attempts=5,
        seed=42,
        q_table_path=str(SOURCE_Q_TABLE),
        output_dir=str(tmp_path / "out"),
    )

    assert file_sha256(SOURCE_Q_TABLE) == before


def test_learning_disabled_keeps_q_table_unchanged(tmp_path):
    out_dir = tmp_path / "out"

    run_attack_evolution(
        scenario_name=SCENARIO,
        attempts=3,
        seed=42,
        q_table_path=str(SOURCE_Q_TABLE),
        output_dir=str(out_dir),
        learn=False,
    )

    source = QLearningAgent()
    source.load(SOURCE_Q_TABLE)
    evolved = QLearningAgent()
    evolved.load(out_dir / "q_table_evolved.json")

    assert evolved.q_table == source.q_table


def test_same_seed_gives_identical_logs(tmp_path):
    first = tmp_path / "first"
    second = tmp_path / "second"

    for out_dir in (first, second):
        run_attack_evolution(
            scenario_name=SCENARIO,
            attempts=5,
            seed=7,
            q_table_path=str(SOURCE_Q_TABLE),
            output_dir=str(out_dir),
        )

    assert (first / "attempt_log.csv").read_bytes() == (
        second / "attempt_log.csv"
    ).read_bytes()


def test_missing_q_table_raises_clear_error(tmp_path):
    with pytest.raises(FileNotFoundError, match="Train the agent first"):
        run_attack_evolution(
            q_table_path=str(tmp_path / "missing.json"),
            output_dir=str(tmp_path / "out"),
        )


def test_invalid_arguments_are_rejected(tmp_path):
    with pytest.raises(ValueError):
        run_attack_evolution(
            attempts=0,
            q_table_path=str(SOURCE_Q_TABLE),
            output_dir=str(tmp_path / "out"),
        )

    with pytest.raises(ValueError):
        run_attack_evolution(
            scenario_name="does_not_exist",
            q_table_path=str(SOURCE_Q_TABLE),
            output_dir=str(tmp_path / "out"),
        )


def test_output_dir_cannot_overwrite_source_table(tmp_path):
    # The evolved table would be written to tmp_path/q_table_evolved.json,
    # which is the source file itself.
    q_path = write_q_table(
        tmp_path / "q_table_evolved.json",
        {(ROUTE_STATE, "server_b"): 1.0},
    )

    with pytest.raises(ValueError, match="overwrite"):
        run_attack_evolution(
            q_table_path=str(q_path),
            output_dir=str(tmp_path),
        )
