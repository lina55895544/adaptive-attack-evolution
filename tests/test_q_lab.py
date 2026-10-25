"""The Q-Learning Lab calculator agrees with the agent's update rule."""

import pytest

from webui.q_lab import compute_update, repeated_updates


def test_non_terminal_update_matches_formula():
    result = compute_update(
        current_q=2.0, reward=-5.0, alpha=0.1, gamma=0.95, next_max=5.0, terminal=False,
    )

    assert result["target"] == pytest.approx(-5.0 + 0.95 * 5.0)
    assert result["td_error"] == pytest.approx(-0.25 - 2.0)
    assert result["new_q"] == pytest.approx(2.0 + 0.1 * (-0.25 - 2.0))
    assert result["matches_agent"] is True


def test_terminal_update_ignores_next_max():
    result = compute_update(
        current_q=2.0, reward=-5.0, alpha=0.1, gamma=0.95, next_max=100.0, terminal=True,
    )

    assert result["future"] == 0.0
    assert result["target"] == pytest.approx(-5.0)
    assert result["new_q"] == pytest.approx(2.0 + 0.1 * (-5.0 - 2.0))


def test_zero_learning_rate_is_rejected():
    with pytest.raises(ValueError):
        compute_update(2.0, 1.0, 0.0, 0.9, 1.0, False)


def test_repeated_updates_move_toward_target_monotonically():
    values = repeated_updates(
        current_q=0.0, reward=1.0, alpha=0.5, gamma=0.0, next_max=0.0,
        terminal=True, steps=20,
    )

    assert values[0] == 0.0
    assert len(values) == 21
    assert all(b >= a for a, b in zip(values, values[1:]))
    assert values[-1] == pytest.approx(1.0, abs=1e-5)


def test_repeated_updates_zero_steps():
    assert repeated_updates(3.0, 1.0, 0.1, 0.9, 1.0, False, 0) == [3.0]
