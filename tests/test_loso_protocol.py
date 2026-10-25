"""The leave-one-scenario-out protocol cannot leak the held-out scenario into training."""

import json

import pytest

from src.baseline_policy import RandomBaselinePolicy
from src.evaluate_agent import evaluate_policy
from src.loso import (
    TRAINING_NAMES,
    AlwaysRoute,
    evaluate_episodes,
    folds,
    online_adaptation,
    route_invariant,
    run_fold,
)
from src.q_learning_agent import QLearningAgent
from src.scenarios import TEST_SCENARIOS
from src.training import train_agent


def test_three_folds_each_holding_out_one_training_scenario():
    splits = folds()

    assert [held for held, _ in splits] == TRAINING_NAMES
    for held, train in splits:
        assert held not in train
        assert sorted(train + [held]) == sorted(TRAINING_NAMES)


def test_training_on_a_fold_writes_only_training_scenario_names(tmp_path):
    held, train = folds()[0]

    agent, results = train_agent(episodes=12, max_steps=10, seed=7,
                                 output_dir=str(tmp_path), scenarios=train)
    names = {key[0][0] for key in agent.q_table}
    scenario_column = {r["scenario"] for r in results}

    assert names <= set(train)
    assert held not in names
    assert scenario_column == set(train)


def test_training_refuses_held_out_and_unknown_scenarios(tmp_path):
    with pytest.raises(ValueError):
        train_agent(episodes=2, output_dir=str(tmp_path), scenarios=["a_very_strong"])
    with pytest.raises(ValueError):
        train_agent(episodes=2, output_dir=str(tmp_path), scenarios=["nope"])
    with pytest.raises(ValueError):
        train_agent(episodes=2, output_dir=str(tmp_path), scenarios=[])


def test_training_starts_from_an_empty_table_and_ignores_files_on_disk(tmp_path):
    """A stale table with held-out keys in the output folder must not be read."""
    stale = [{"state": ["a_very_strong", "web_server", "NOT_DETECTED", 2],
              "action": "server_b", "value": 99.0}]
    (tmp_path / "q_table.json").write_text(json.dumps(stale), encoding="utf-8")

    agent, _ = train_agent(episodes=6, seed=3, output_dir=str(tmp_path),
                           scenarios=["balanced"])

    assert ("a_very_strong", "web_server", "NOT_DETECTED", 2) not in {k[0] for k in agent.q_table}
    assert all(k[0][0] == "balanced" for k in agent.q_table)


def test_held_out_test_scenarios_are_never_training_scenarios():
    assert not set(TEST_SCENARIOS) & set(TRAINING_NAMES)


def test_fold_evaluation_is_on_the_held_out_scenario_only(tmp_path):
    held, train = folds()[0]

    results, per_episode = run_fold(held, train, seed=11, output_dir=str(tmp_path),
                                    train_episodes=12, eval_episodes=10)

    assert {r["held_out"] for r in results} == {held}
    assert {r["train_scenarios"] for r in results} == {"|".join(train)}
    aware = next(r for r in results if r["policy"] == "Q-learning (scenario-aware)")
    assert aware["aware_table_entries_for_held_out"] == 0


def test_fold_tables_are_saved_and_reloaded_for_evaluation(tmp_path):
    held, train = folds()[1]

    run_fold(held, train, seed=5, output_dir=str(tmp_path),
             train_episodes=6, eval_episodes=3)

    saved = tmp_path / held / "seed_5" / "scenario_agnostic" / "q_table.json"
    assert saved.is_file()
    assert all(k["state"][0] == "*" for k in json.loads(saved.read_text(encoding="utf-8")))


def test_per_episode_protocol_reproduces_evaluate_policy_scores():
    agent = QLearningAgent(seed=42, scenario_aware=True)
    agent.load("outputs/training_multiscenario/q_table.json")

    rows = evaluate_episodes(agent, "a_strong_b_weak", seed=42, episodes=100)
    loop = evaluate_policy(agent, "a_strong_b_weak", episodes=100, seed=42)

    assert sum(r["success"] for r in rows) / 100 * 100 == pytest.approx(loop["success_rate"])


def test_random_baseline_matches_evaluate_policy_per_episode():
    rows = evaluate_episodes(RandomBaselinePolicy(seed=42), "balanced", seed=42, episodes=100)
    loop = evaluate_policy(RandomBaselinePolicy(seed=42), "balanced", episodes=100, seed=42)

    assert sum(r["success"] for r in rows) / 100 * 100 == pytest.approx(loop["success_rate"])


def test_route_invariance_is_computed_from_the_sensors():
    assert route_invariant("balanced") is True
    assert route_invariant("a_strong_b_weak") is False
    assert route_invariant("b_strong_a_weak") is False


def test_always_route_policy_takes_its_route_when_available():
    policy = AlwaysRoute("server_b")

    assert policy.select_action(None, ["internal_server", "server_b"]) == "server_b"
    assert policy.select_action(None, ["internal_server"]) == "internal_server"


def test_fold_results_are_reproducible(tmp_path):
    held, train = folds()[2]
    first, _ = run_fold(held, train, seed=9, output_dir=str(tmp_path / "a"),
                        train_episodes=12, eval_episodes=20)
    second, _ = run_fold(held, train, seed=9, output_dir=str(tmp_path / "b"),
                         train_episodes=12, eval_episodes=20)

    assert first == second


def test_online_adaptation_is_separate_and_reproducible():
    first = online_adaptation("a_strong_b_weak", seed=42, attempts=30)
    second = online_adaptation("a_strong_b_weak", seed=42, attempts=30)

    assert first == second
    assert set(first) >= {"first_half_server_b_share", "second_half_server_b_share"}
