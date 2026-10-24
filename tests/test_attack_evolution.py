import csv

from src.attack_evolution import run_attack_evolution
from src.q_learning_agent import QLearningAgent


def test_q_value_decreases_after_negative_reward():
    agent = QLearningAgent(seed=42)
    state = ("test_scenario", "web_server", "RETRY", 2)
    actions = ["internal_server", "server_b"]

    agent.update(
        state,
        "server_b",
        2.0,
        state,
        actions,
        done=False,
    )
    q_after_success = agent.get_q_values(state, actions)["server_b"]

    agent.update(
        state,
        "server_b",
        -10.0,
        state,
        actions,
        done=False,
    )
    q_after_block = agent.get_q_values(state, actions)["server_b"]

    assert q_after_block < q_after_success

def test_agent_selects_alternative_when_blocked_route_becomes_worse():
    agent = QLearningAgent(
        alpha=0.1,
        gamma=0.95,
        epsilon=0.0,
        epsilon_min=0.0,
        seed=42,
    )

    state = ("test_scenario", "web_server", "RETRY", 2)
    actions = ["internal_server", "server_b"]

    # Before the block, server_b has the higher Q value.
    agent.q_table[(state, "server_b")] = 2.0
    agent.q_table[(state, "internal_server")] = 1.0

    # Simulate a negative reward after server_b is blocked.
    agent.update(
        state=state,
        action="server_b",
        reward=-10.0,
        next_state=state,
        next_available_actions=actions,
        done=False,
    )

    q_values = agent.get_q_values(state, actions)

    assert q_values["server_b"] < q_values["internal_server"]

    chosen_action = agent.select_action(
        state,
        actions,
        training=False,
    )

    assert chosen_action == "internal_server"



def test_attack_evolution_records_real_attempt_outcomes(tmp_path):
    from pathlib import Path

    source_q_table = Path("outputs/training_multiscenario/q_table.json")
    assert source_q_table.is_file(), "Training Q-table is missing"

    records = run_attack_evolution(
        scenario_name="a_strong_b_weak",
        attempts=10,
        seed=42,
        q_table_path=str(source_q_table),
        output_dir=str(tmp_path),
    )

    route_records = [
        row for row in records
        if row["from_node"] == "web_server"
    ]

    assert len(route_records) == 10

    for index, row in enumerate(route_records):
        if index == 0:
            assert row["previous_attempt_outcome"] == "NONE"
        else:
            assert (
                row["previous_attempt_outcome"]
                == route_records[index - 1]["outcome"]
            )

    log_path = tmp_path / "attempt_log.csv"
    assert log_path.is_file()

    with log_path.open(encoding="utf-8", newline="") as file:
        saved_rows = list(csv.DictReader(file))

    assert len(saved_rows) == len(records)
