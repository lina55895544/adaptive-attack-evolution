"""The session engine records every attempt and keeps the learning rule intact."""

import json

import pytest

from src.baseline_policy import FixedBaselinePolicy, RandomBaselinePolicy
from src.q_learning_agent import QLearningAgent
from src.session import run_session
from src.timeline import q_update_check
from src.network_model import build_network

TRAINED = "outputs/training_multiscenario/q_table.json"


def agent_with(table=TRAINED, aware=True, seed=42):
    agent = QLearningAgent(alpha=0.1, gamma=0.95, epsilon=0.0, epsilon_min=0.0,
                           seed=seed, scenario_aware=aware)
    agent.load(table)
    return agent


def test_events_are_ordered_and_typed():
    result = run_session(agent_with(), "a_strong_b_weak", attempts=5, seed=3, learn=True)

    indices = [e["event_index"] for e in result.events]
    assert indices == list(range(len(result.events)))
    assert result.events[0]["event_type"] == "attempt_start"
    assert sum(e["event_type"] == "attempt_start" for e in result.events) == 5
    assert sum(e["event_type"] == "attempt_end" for e in result.events) == 5


def test_decisions_follow_the_graph_and_reach_consistent_nodes():
    graph = build_network()
    result = run_session(agent_with(), "balanced", attempts=20, seed=9, learn=False)

    for event in result.events:
        if event["event_type"] != "decision":
            continue
        assert graph.has_edge(event["from_node"], event["to_node"])
        if event["transition_allowed"]:
            assert event["current_node_after"] == event["to_node"]
        else:
            assert event["current_node_after"] == event["from_node"]
            assert event["outcome"] == "BLOCKED"


def test_blocked_decision_terminates_its_attempt_and_nothing_follows():
    result = run_session(agent_with(), "a_strong_b_weak", attempts=60, seed=2026, learn=True)

    by_attempt = {}
    for event in result.events:
        by_attempt.setdefault(event["attempt"], []).append(event)

    blocked_seen = False
    for attempt, events in by_attempt.items():
        decisions = [e for e in events if e["event_type"] == "decision"]
        end = events[-1]
        assert end["event_type"] == "attempt_end"
        for i, decision in enumerate(decisions):
            if decision["outcome"] == "BLOCKED":
                blocked_seen = True
                assert decision["terminated"] is True
                assert decision["terminal_reason"] == "blocked"
                assert i == len(decisions) - 1, "no transition after a blocked one"
        if decisions and decisions[-1]["terminated"]:
            assert end["terminal_reason"] == decisions[-1]["terminal_reason"]
    assert blocked_seen, "this seed should produce at least one blocked attempt"


def test_reached_database_is_recorded_consistently():
    result = run_session(agent_with(), "balanced",
                         attempts=30, seed=5, learn=False)

    for summary in result.summaries:
        if summary["reached_database"]:
            assert summary["final_node"] == "database"
            assert summary["terminal_reason"] == "reached_database"


def test_learning_updates_follow_the_rule_for_every_recorded_decision():
    result = run_session(agent_with(), "a_strong_b_weak", attempts=30, seed=11, learn=True)

    checks = [q_update_check(e) for e in result.events if e["event_type"] == "decision"]
    checked = [c for c in checks if c and c.get("checkable")]
    assert checked
    assert all(c["matches"] for c in checked)


def test_terminal_update_uses_reward_only():
    result = run_session(agent_with(), "a_strong_b_weak", attempts=60, seed=2026, learn=True)

    terminal = [e for e in result.events
                if e["event_type"] == "decision" and e["terminated"]]
    assert terminal
    for event in terminal:
        assert event["future_q"] == 0.0
        assert event["target"] == pytest.approx(event["reward"])


def test_without_learning_the_table_is_unchanged():
    agent = agent_with()
    before = dict(agent.q_table)

    result = run_session(agent, "a_strong_b_weak", attempts=10, seed=1, learn=False)

    assert agent.q_table == before
    assert result.learning is False
    assert all(not e["learning_update"] for e in result.events if e["event_type"] == "decision")


def test_learning_changes_the_table_in_memory_only():
    agent = agent_with()
    before = dict(agent.q_table)

    run_session(agent, "a_strong_b_weak", attempts=10, seed=1, learn=True)

    assert agent.q_table != before


def test_baseline_policies_have_no_q_fields_and_never_learn():
    for policy in (RandomBaselinePolicy(seed=4), FixedBaselinePolicy()):
        result = run_session(policy, "balanced", attempts=5, seed=4, learn=True)
        decisions = [e for e in result.events if e["event_type"] == "decision"]
        assert decisions
        assert all(e["q_values_before"] == {} for e in decisions)
        assert all(e["learning_update"] is False for e in decisions)


def test_same_seed_reproduces_the_event_sequence():
    first = run_session(agent_with(), "a_strong_b_weak", attempts=15, seed=8, learn=True)
    second = run_session(agent_with(), "a_strong_b_weak", attempts=15, seed=8, learn=True)

    assert json.dumps(first.events, sort_keys=True) == json.dumps(second.events, sort_keys=True)


def test_invalid_arguments_are_rejected():
    with pytest.raises(ValueError):
        run_session(FixedBaselinePolicy(), "balanced", attempts=0, seed=1)
    with pytest.raises(ValueError):
        run_session(FixedBaselinePolicy(), "balanced", attempts=1, seed=1, max_steps=0)
    with pytest.raises(ValueError):
        run_session(FixedBaselinePolicy(), "not_a_scenario", attempts=1, seed=1)
