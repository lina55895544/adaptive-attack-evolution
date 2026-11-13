"""The route-change survey is deterministic and classifies every change."""

from pathlib import Path

import pytest

from src.route_survey import survey

EXPERIMENTS = Path("outputs/experiments")


@pytest.mark.skipif(not (EXPERIMENTS / "seed_42").is_dir(), reason="experiments not generated")
def test_survey_rows_are_consistent_with_recorded_changes():
    summary, changes = survey(attempts=30, seeds=[42], scenarios=["a_strong_b_weak"])

    assert len(summary) == 2  # aware and agnostic tables for seed 42
    assert len(changes) == sum(row["preferred_action_changes"] + row["tie_break_changes"]
                               for row in summary)
    for row in summary:
        assert row["learned_route_changes"] <= row["route_changes"]
        assert row["unexplained_changes"] == 0
        assert row["reached_database"] <= row["attempts"]
        assert row["attempts_with_block"] <= row["attempts"]
        assert row["blocked_transitions"] >= row["attempts_with_block"]


@pytest.mark.skipif(not (EXPERIMENTS / "seed_42").is_dir(), reason="experiments not generated")
def test_survey_is_reproducible():
    first = survey(attempts=20, seeds=[42], scenarios=["b_strong_a_weak"])
    second = survey(attempts=20, seeds=[42], scenarios=["b_strong_a_weak"])

    assert first == second


def test_survey_skips_missing_tables(tmp_path):
    summary, changes = survey(attempts=5, seeds=[7], experiments_root=tmp_path)

    assert summary == []
    assert changes == []
