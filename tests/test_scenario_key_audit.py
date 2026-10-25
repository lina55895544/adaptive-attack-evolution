"""Facts about the scenario-aware Q-table on held-out scenarios.

These tests pin down what the evaluation actually does. They do not assert that
Q-learning is better or worse than the baselines. The held-out scores are equal to
Random because the table has no entries for those scenarios, so the greedy choice
is a uniform tie-break drawn from the same random stream.
"""

import pytest

from src.audit_scenario_keys import HELD_OUT, _episode
from src.baseline_policy import RandomBaselinePolicy
from src.evaluate_agent import evaluate_policy
from src.q_learning_agent import QLearningAgent
from src.session import SessionStream
from src.simulation_environment import SimulationEnvironment

TABLE = "outputs/training_multiscenario/q_table.json"


@pytest.fixture(scope="module")
def trained():
    agent = QLearningAgent(seed=42, scenario_aware=True)
    agent.load(TABLE)
    return agent


def test_table_keys_contain_only_training_scenario_names(trained):
    names = {key[0][0] for key in trained.q_table}

    assert names == {"a_strong_b_weak", "b_strong_a_weak", "balanced"}
    assert not names & set(HELD_OUT)


def test_training_and_evaluation_build_the_same_key_format(trained):
    env = SimulationEnvironment(scenario_name="a_strong_b_weak", seed=1)
    state = env.reset()
    state, _ = env.step("internet")
    state, _ = env.step("web_server")

    # Training builds keys from the live state (agent.state_key(state)).
    # Evaluation passes the same live state into select_action, which calls the same method.
    assert trained.state_key(state) == ("a_strong_b_weak", "web_server", "NOT_DETECTED", 2)
    assert trained.state_key(state) == trained.state_key(
        ("a_strong_b_weak", "web_server", "NOT_DETECTED", 2)
    )


def test_held_out_decisions_have_no_table_entries():
    """Every decision made on a held-out scenario is an unseen state."""
    from src.audit_scenario_keys import audit

    _, decisions, summary = audit(TABLE, scenarios=list(HELD_OUT), episodes=20)

    assert decisions
    assert all(not d["key_in_table"] for d in decisions)
    assert all(row["decisions_with_key_in_table"] == 0 for row in summary)


def test_held_out_q_values_are_zero_so_choices_are_uniform_ties(trained):
    env = SimulationEnvironment(scenario_name="a_very_strong", seed=43)
    state = env.reset()
    state, _ = env.step("internet")
    state, _ = env.step("web_server")

    q = trained.get_q_values(state, ["internal_server", "server_b"])

    assert q == {"internal_server": 0.0, "server_b": 0.0}


@pytest.mark.parametrize("scenario", ["a_very_strong", "weak_both"])
def test_q_learning_and_random_make_identical_choices_on_held_out(scenario):
    """Same random stream, same tie list: identical actions in every episode."""
    q_agent = QLearningAgent(seed=42, scenario_aware=True)
    q_agent.load(TABLE)
    random_policy = RandomBaselinePolicy(seed=42)

    for episode in range(1, 41):
        _, q_actions = _episode(q_agent, scenario, episode, 10)
        _, r_actions = _episode(random_policy, scenario, episode, 10)
        assert q_actions == r_actions, f"episode {episode}"


def test_identical_scores_on_held_out_match_random_exactly(trained):
    q_agent = QLearningAgent(seed=42, scenario_aware=True)
    q_agent.load(TABLE)

    q = evaluate_policy(q_agent, "a_very_strong", episodes=200, seed=42)
    r = evaluate_policy(RandomBaselinePolicy(seed=42), "a_very_strong", episodes=200, seed=42)

    assert q["success_rate"] == r["success_rate"]
    assert q["average_reward"] == r["average_reward"]


def test_in_distribution_policy_is_different_from_random(trained):
    """Control: where the table has entries, the policy does differ from Random."""
    q_agent = QLearningAgent(seed=42, scenario_aware=True)
    q_agent.load(TABLE)

    q = evaluate_policy(q_agent, "a_strong_b_weak", episodes=200, seed=42)
    r = evaluate_policy(RandomBaselinePolicy(seed=42), "a_strong_b_weak", episodes=200, seed=42)

    assert q["success_rate"] != r["success_rate"]


def test_legacy_shared_agent_reproduces_the_old_scores():
    """The 72/76/99/94 values in outputs/evaluation_multiscenario came from one agent
    shared across scenarios, which carries its random stream from one scenario to the next.
    Re-running that procedure reproduces the old numbers exactly."""
    agent = QLearningAgent(seed=42, scenario_aware=True)
    agent.load(TABLE)
    expected = {"a_very_strong": 72.0, "b_very_strong": 76.0, "weak_both": 99.0, "tightening": 94.0}

    for scenario, value in expected.items():
        q = evaluate_policy(agent, scenario, episodes=100, seed=42)
        assert q["success_rate"] == value, scenario


def test_session_stream_uses_the_same_keys_as_evaluation(trained):
    """The live engine and the evaluation read the same key format."""
    stream = SessionStream(QLearningAgent(seed=42, scenario_aware=True), "a_very_strong",
                           attempts=1, seed=5)
    stream.policy.load(TABLE)
    first = stream.next_event()

    assert first["event_type"] == "attempt_start"
    decision = stream.next_event()
    assert decision["state"]["scenario"] == "a_very_strong"
    assert all(k[0][0] != "a_very_strong" for k in trained.q_table)
