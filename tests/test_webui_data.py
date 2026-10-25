"""Loaders for the dashboard: missing, empty, malformed and legacy inputs."""

import json

import pandas as pd

from webui import data


def test_missing_csv_is_reported_not_substituted(tmp_path):
    loaded = data.load_csv(tmp_path / "nope.csv", required=["a"])

    assert loaded.status == "missing"
    assert loaded.data is None
    assert not loaded.ok


def test_empty_file_and_header_only_are_distinguished(tmp_path):
    empty = tmp_path / "empty.csv"
    empty.write_text("", encoding="utf-8")
    header_only = tmp_path / "header.csv"
    header_only.write_text("a,b\n", encoding="utf-8")

    assert data.load_csv(empty, ["a"]).status == "empty"
    assert data.load_csv(header_only, ["a", "b"]).status == "empty"


def test_missing_columns_are_named(tmp_path):
    path = tmp_path / "old.csv"
    path.write_text("attempt,outcome\n1,BLOCKED\n", encoding="utf-8")

    loaded = data.load_csv(path, required=["attempt", "prior_feedback"])

    assert loaded.status == "incompatible"
    assert "prior_feedback" in loaded.message


def test_valid_csv_loads(tmp_path):
    path = tmp_path / "ok.csv"
    path.write_text("a,b\n1,2\n", encoding="utf-8")

    loaded = data.load_csv(path, required=["a"])

    assert loaded.ok
    assert loaded.data.iloc[0]["b"] == 2


def test_malformed_json_is_reported(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text("{not json", encoding="utf-8")

    assert data.load_json_list(path).status == "malformed"


def test_json_list_wrong_type_is_malformed(tmp_path):
    path = tmp_path / "dict.json"
    path.write_text("{}", encoding="utf-8")

    assert data.load_json_list(path).status == "malformed"


def test_legacy_q_table_is_incompatible(tmp_path):
    path = tmp_path / "legacy.json"
    path.write_text(json.dumps([
        {"state": ["web_server", "NONE", 10], "action": "server_b", "value": 1.0},
    ]), encoding="utf-8")

    loaded = data.load_q_table(path)

    assert loaded.status == "incompatible"
    assert "legacy" in loaded.message


def test_q_table_loads_into_rows(tmp_path):
    path = tmp_path / "q.json"
    path.write_text(json.dumps([
        {"state": ["balanced", "web_server", "NOT_DETECTED", 2],
         "action": "server_b", "value": 3.5},
    ]), encoding="utf-8")

    loaded = data.load_q_table(path)

    assert loaded.ok
    row = loaded.data.iloc[0]
    assert (row["scenario"], row["node"], row["steps"], row["action"]) == (
        "balanced", "web_server", 2, "server_b",
    )
    assert row["q_value"] == 3.5


def test_discover_seed_dirs_sorted_and_filtered(tmp_path):
    for name in ["seed_123", "seed_42", "notes", "seed_x"]:
        (tmp_path / name).mkdir()
    (tmp_path / "seed_7.txt").write_text("", encoding="utf-8")

    found = data.discover_seed_dirs(tmp_path)

    assert [seed for seed, _ in found] == [42, 123]


def test_discover_seed_dirs_missing_root(tmp_path):
    assert data.discover_seed_dirs(tmp_path / "absent") == []


def test_nodes_from_transitions_tracks_block():
    rows = [
        {"from_node": "attacker", "to_node": "internet", "transition_allowed": True},
        {"from_node": "internet", "to_node": "web_server", "transition_allowed": "True"},
        {"from_node": "web_server", "to_node": "server_b", "transition_allowed": False},
    ]

    nodes, blocked_at = data.nodes_from_transitions(rows)

    assert nodes == ["attacker", "internet", "web_server"]
    assert blocked_at == "server_b"


def test_outcome_table_includes_zero_counts():
    table = data.outcome_table(["NOT_DETECTED", "NOT_DETECTED", "BLOCKED"])

    counts = dict(zip(table["outcome"], table["count"]))
    assert counts == {"NOT_DETECTED": 2, "DETECTED": 0, "BLOCKED": 1}
    assert round(table.set_index("outcome").loc["BLOCKED", "rate_percent"], 4) == 33.3333


def test_outcome_table_empty_input():
    table = data.outcome_table([])

    assert table["count"].sum() == 0
    assert (table["rate_percent"] == 0).all()


def test_aggregate_across_seeds_mean_and_std():
    frames = {
        1: pd.DataFrame({"scenario": ["s"], "policy": ["Random"],
                         "success_rate": [60.0], "average_reward": [5.0]}),
        2: pd.DataFrame({"scenario": ["s"], "policy": ["Random"],
                         "success_rate": [70.0], "average_reward": [7.0]}),
    }

    summary = data.aggregate_across_seeds(frames)

    row = summary.iloc[0]
    assert row["success_rate_mean"] == 65.0
    assert round(row["success_rate_std"], 4) == 7.0711
    assert row["n_seeds"] == 2


def test_aggregate_across_seeds_no_input():
    assert data.aggregate_across_seeds({}).empty
