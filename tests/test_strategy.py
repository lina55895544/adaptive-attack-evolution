"""The strategy criterion separates learning, tie-breaks and real route changes."""

from pathlib import Path

import pytest

from src.q_learning_agent import QLearningAgent
from src.session import run_session
from src.strategy import analyse_strategy

STATE = {"scenario": "s", "node": "web_server", "previous_outcome": "NOT_DETECTED", "steps": 2}
CHOICE = ["internal_server", "server_b"]


def decision(index, attempt, chosen, q_before, learning=True, q_after=None, is_tie=False):
    greedy = None
    best = max(q_before.values())
    winners = [a for a, v in q_before.items() if v == best]
    if len(winners) == 1:
        greedy = winners[0]
    return {
        "event_type": "decision",
        "event_index": index,
        "attempt": attempt,
        "from_node": "web_server",
        "to_node": chosen,
        "available_actions": CHOICE,
        "state": dict(STATE),
        "q_values_before": q_before,
        "selected_q_before": q_before[chosen],
        "learning_update": learning,
        "q_after": q_after if q_after is not None else q_before[chosen],
        "outcome": "NOT_DETECTED",
        "is_tie": is_tie or greedy is None,
    }


def test_value_update_without_preference_change_is_not_a_strategy_change():
    events = [
        decision(0, 1, "server_b", {"internal_server": 1.0, "server_b": 5.0}, q_after=5.5),
        decision(1, 2, "server_b", {"internal_server": 1.0, "server_b": 5.5}, q_after=5.9),
    ]

    result = analyse_strategy(events)

    assert result["changes"] == []
    assert result["counts"]["preferred_action_changed"] == 0
    assert result["counts"]["value_updates_without_preference_change"] == 1


def test_preferred_action_change_followed_by_choice_is_a_strategy_change():
    events = [
        decision(0, 1, "internal_server", {"internal_server": 2.0, "server_b": 1.0}),
        decision(1, 2, "server_b", {"internal_server": 1.0, "server_b": 1.5}),
    ]

    result = analyse_strategy(events)

    assert result["counts"]["preferred_action_changed"] == 1
    change = result["changes"][0]
    assert change["kind"] == "preferred_action_changed"
    assert change["previous_preferred"] == "internal_server"
    assert change["preferred"] == "server_b"
    assert change["scope"] == "cross_attempt"
    assert result["counts"]["cross_attempt_preference_changes"] == 1
    assert result["counts"]["within_attempt_preference_changes"] == 0
    assert [r["to_choice"] for r in result["route_changes"]] == ["server_b"]
    assert result["route_changes"][0]["learned"] is True


def test_preference_change_after_blocked_retry_is_within_attempt():
    events = []
    choices = [
        ("server_b", {"internal_server": 2.0, "server_b": 5.0}, "BLOCKED", 3.0),
        ("server_b", {"internal_server": 2.0, "server_b": 3.0}, "BLOCKED", 1.0),
        ("internal_server", {"internal_server": 2.0, "server_b": 1.0}, "NOT_DETECTED", 2.1),
    ]
    for index, (chosen, q_values, outcome, q_after) in enumerate(choices):
        decision_id = f"attempt-1-decision-{index + 1}"
        events.extend([
            {
                "event_type": "decision_made", "event_index": index * 3 + 1,
                "sequence_number": index * 3 + 1, "decision_id": decision_id,
                "attempt": 1, "from_node": "web_server", "to_node": chosen,
                "available_actions": CHOICE, "state": {
                    "scenario": "s", "node": "web_server",
                    "defense_mode": False, "progress_steps": 2,
                },
                "q_values_before": q_values,
                "selected_q_before": q_values[chosen],
            },
            {
                "event_type": "defense_responded", "event_index": index * 3 + 2,
                "sequence_number": index * 3 + 2, "decision_id": decision_id,
                "outcome": outcome, "detected": outcome == "BLOCKED",
                "transition_allowed": outcome != "BLOCKED",
            },
            {
                "event_type": "q_updated", "event_index": index * 3 + 3,
                "sequence_number": index * 3 + 3, "decision_id": decision_id,
                "q_after": q_after, "learning_update": True,
            },
        ])

    result = analyse_strategy(events)

    change, = [c for c in result["changes"]
               if c["kind"] == "preferred_action_changed"]
    assert change["attempt"] == change["previous_attempt"] == 1
    assert change["scope"] == "within_attempt"
    assert result["counts"]["preferred_action_changed"] == 1
    assert result["counts"]["within_attempt_preference_changes"] == 1
    assert result["counts"]["cross_attempt_preference_changes"] == 0
    assert result["route_changes"] == []


def test_tie_break_route_change_is_not_called_a_learned_change():
    events = [
        decision(0, 1, "internal_server", {"internal_server": 2.0, "server_b": 2.0}, learning=False,
                 is_tie=True),
        decision(1, 2, "server_b", {"internal_server": 2.0, "server_b": 2.0}, learning=False,
                 is_tie=True),
    ]

    result = analyse_strategy(events)

    assert result["counts"]["preferred_action_changed"] == 0
    assert result["counts"]["tie_break_change"] == 1
    assert result["route_changes"][0]["learned"] is False


def test_route_unchanged_reports_no_route_change():
    events = [
        decision(0, 1, "server_b", {"internal_server": 1.0, "server_b": 5.0}),
        decision(1, 2, "server_b", {"internal_server": 1.0, "server_b": 6.0}),
    ]

    result = analyse_strategy(events)

    assert result["route_changes"] == []
    assert [r["choice"] for r in result["routes"]] == ["server_b", "server_b"]


def test_end_to_end_route_change_is_a_recorded_policy_decision():
    """A real session where learning switches the route after blocks.

    Seed 2026, agnostic table, a_strong_b_weak: the trained table prefers
    internal_server, learning moves the preference to server_b, and the
    chosen route follows it. Skipped if the saved table is absent.
    """
    table = Path("outputs/experiments/seed_2026/training_scenario_agnostic/q_table.json")
    if not table.is_file():
        pytest.skip("saved experiment table not available")
    agent = QLearningAgent(alpha=0.1, gamma=0.95, epsilon=0.0, epsilon_min=0.0,
                           seed=2026, scenario_aware=False)
    agent.load(table)
    if any(not isinstance(state[2], bool) for state, _ in agent.q_table):
        pytest.skip("saved Q-table predates the defense_mode/progress_steps state schema")

    result = run_session(agent, "a_strong_b_weak", attempts=200, seed=2026, learn=True)
    analysis = analyse_strategy(result.events)

    learned = [c for c in analysis["route_changes"] if c["learned"]]
    assert learned, "expected at least one learned route change in this run"
    for change in learned:
        assert change["to_choice"] == change["preferred"]


def test_fixed_route_never_reports_a_change_on_a_stable_table():
    table = Path("outputs/experiments/seed_42/training_scenario_aware/q_table.json")
    if not table.is_file():
        pytest.skip("saved experiment table not available")
    agent = QLearningAgent(alpha=0.1, gamma=0.95, epsilon=0.0, epsilon_min=0.0,
                           seed=42, scenario_aware=True)
    agent.load(table)
    if any(not isinstance(state[2], bool) for state, _ in agent.q_table):
        pytest.skip("saved Q-table predates the defense_mode/progress_steps state schema")

    result = run_session(agent, "a_strong_b_weak", attempts=50, seed=42, learn=True)
    analysis = analyse_strategy(result.events)

    assert analysis["route_changes"] == []
    assert {r["choice"] for r in analysis["routes"]} == {"server_b"}
