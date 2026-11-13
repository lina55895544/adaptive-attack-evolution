import pandas as pd
import json
from pathlib import Path
import pytest

from webui.research_dashboard import (
    defense_shares, filter_evaluations, feedback_sequence, learning_evidence,
    policy_comparison, summarize_performance,
)


def _event(event_type, decision_id, attempt=1, **values):
    return {
        "event_type": event_type, "decision_id": decision_id, "attempt": attempt,
        "event_index": values.pop("event_index", 1),
        **values,
    }


def test_performance_uses_attempt_weighted_rates_and_recorded_denominators():
    frame = pd.DataFrame([
        {"scenario": "s", "policy": "Q-learning", "seed": 42, "episodes": 10,
         "success_rate": 80.0, "average_reward": 2.0, "decision_count": 100,
         "detection_count": 20, "blocked_transitions": 5},
        {"scenario": "s", "policy": "Q-learning", "seed": 123, "episodes": 30,
         "success_rate": 50.0, "average_reward": 6.0, "decision_count": 180,
         "detection_count": 36, "blocked_transitions": 9},
    ])
    result = summarize_performance(frame, "Q-learning", "s")
    assert result["attempts"] == 40
    assert result["seeds"] == 2
    assert result["reach_rate"] == 57.5
    assert result["mean_reward"] == 5.0
    assert result["mean_decisions"] == 7.0
    assert result["detection_rate"] == 0.2
    assert result["block_rate"] == 0.05


def test_policy_comparison_reports_descriptive_seed_spread_and_filtering():
    frame = pd.DataFrame([
        {"scenario": "s", "policy": "Q-learning", "seed": 42, "success_rate": 80},
        {"scenario": "s", "policy": "Q-learning", "seed": 123, "success_rate": 60},
        {"scenario": "t", "policy": "Q-learning", "seed": 42, "success_rate": 20},
        {"scenario": "s", "policy": "Random", "seed": 42, "success_rate": 30},
    ])
    filtered = filter_evaluations([frame], scenarios=["s"], policies=["Q-learning"])
    summary = policy_comparison(filtered, "s")
    row = summary.iloc[0]
    assert row["n_seeds"] == 2
    assert row["success_rate_mean"] == 70
    assert row["success_rate_std"] > 0


def test_defense_shares_treat_blocks_as_subset_and_preserve_legacy_combined_count():
    modern = pd.DataFrame([{
        "scenario": "s", "policy": "Q-learning", "decision_count": 100,
        "detection_count": 30, "blocked_transitions": 10,
    }])
    rows = defense_shares(modern)
    counts = dict(zip(rows["outcome"], rows["count"]))
    assert counts == {
        "Not detected": 70,
        "Detected · movement allowed": 20,
        "Blocked": 10,
    }
    assert abs(rows["share"].sum() - 1.0) < 1e-12
    legacy = defense_shares(modern.drop(columns=["blocked_transitions"]))
    assert "Detected / blocked (combined)" in set(legacy["outcome"])


def test_learning_evidence_separates_updates_from_behavior_and_exploration():
    events = [
        _event("decision_made", "d1", event_index=1, sequence_number=1,
               state={"scenario": "s", "node": "attacker", "defense_mode": False,
                      "progress_steps": 0}, from_node="attacker", to_node="web",
               available_actions=["web", "mail"], q_values_before={"web": 2, "mail": 1},
               is_tie=False, is_exploration=True),
        _event("defense_responded", "d1", event_index=2, sequence_number=2,
               outcome="BLOCKED", detected=True, transition_allowed=False,
               from_node="attacker", to_node="web"),
        _event("q_updated", "d1", event_index=3, sequence_number=3,
               learning_update=True, q_after=1.0),
        _event("decision_made", "d2", attempt=2, event_index=4, sequence_number=4,
               state={"scenario": "s", "node": "attacker", "defense_mode": False,
                      "progress_steps": 0}, from_node="attacker", to_node="mail",
               available_actions=["web", "mail"], q_values_before={"web": 1, "mail": 2},
               is_tie=False, is_exploration=False),
        _event("defense_responded", "d2", attempt=2, event_index=5, sequence_number=5,
               outcome="NOT_DETECTED", detected=False, transition_allowed=True,
               from_node="attacker", to_node="mail"),
        _event("q_updated", "d2", attempt=2, event_index=6, sequence_number=6,
               learning_update=True, q_after=2.1),
    ]
    result = learning_evidence(events)
    assert result["q_updates"] == 2
    assert result["blocked_decisions_followed_by_q"] == 1
    assert result["verified_preferred_action_changes"] == 1
    assert result["route_changes"] == 1
    assert result["exploratory_actions"] == 1
    assert result["random_tie_breaks"] == 0


def test_feedback_sequence_labels_same_attempt_and_cross_attempt_chronology():
    events = [
        _event("decision_made", "a", attempt=1, event_index=1, sequence_number=1,
               state={"scenario": "s", "node": "a"}, from_node="a", to_node="b",
               available_actions=["b"]),
        _event("defense_responded", "a", attempt=1, event_index=2, sequence_number=2,
               outcome="BLOCKED", transition_allowed=False, detected=True),
        _event("q_updated", "a", attempt=1, event_index=3, sequence_number=3,
               learning_update=True, q_after=0.0),
        _event("decision_made", "b", attempt=1, event_index=4, sequence_number=4,
               state={"scenario": "s", "node": "a"}, from_node="a", to_node="c",
               available_actions=["c"]),
        _event("defense_responded", "b", attempt=1, event_index=5, sequence_number=5,
               outcome="NOT_DETECTED", transition_allowed=True),
        _event("decision_made", "c", attempt=2, event_index=6, sequence_number=6,
               state={"scenario": "s", "node": "a"}, from_node="a", to_node="b",
               available_actions=["b"]),
        _event("defense_responded", "c", attempt=2, event_index=7, sequence_number=7,
               outcome="NOT_DETECTED", transition_allowed=True),
    ]
    same_attempt = feedback_sequence(events, "a")
    assert same_attempt["next_decision"]["decision_id"] == "b"
    assert same_attempt["same_attempt_continuation"]
    cross_attempt = feedback_sequence(events, "b")
    assert cross_attempt["next_decision"]["decision_id"] == "c"
    assert cross_attempt["next_relation"] == "cross_attempt_chronology"


def test_learning_summary_matches_a_real_saved_v3_r2_event_log():
    path = (Path(__file__).resolve().parents[1] / "outputs" / "experiments_v3_r2"
            / "sensor_c_off" / "seed_123" / "attack_evolution"
            / "a_strong_b_weak" / "events.json")
    if not path.is_file():
        pytest.skip("the versioned seed-123 event log is not present")
    events = json.loads(path.read_text(encoding="utf-8"))
    result = learning_evidence(events)
    assert result["decisions"] == 201
    assert result["q_updates"] == 201
    assert result["blocked_decisions_followed_by_q"] == 1
    assert result["verified_preferred_action_changes"] == 0
    assert result["route_changes"] == 0
