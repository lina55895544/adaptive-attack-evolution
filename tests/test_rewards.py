import unittest

from src.defense_model import DefenseOutcome
from src.rewards import (
    BLOCKED_REWARD,
    DETECTED_REWARD,
    NOT_DETECTED_REWARD,
    TARGET_BONUS,
    transition_reward,
)


class TestTransitionReward(unittest.TestCase):

    def test_blocked_transition_is_penalised(self):
        self.assertEqual(
            transition_reward(DefenseOutcome.BLOCKED, False, "server_b"),
            BLOCKED_REWARD,
        )

    def test_detected_transition_is_small_penalty(self):
        self.assertEqual(
            transition_reward(DefenseOutcome.DETECTED, True, "server_b"),
            DETECTED_REWARD,
        )

    def test_not_detected_transition_is_reward(self):
        self.assertEqual(
            transition_reward(DefenseOutcome.NOT_DETECTED, True, "server_b"),
            NOT_DETECTED_REWARD,
        )

    def test_database_bonus_only_when_allowed(self):
        allowed = transition_reward(
            DefenseOutcome.NOT_DETECTED, True, "database"
        )
        self.assertEqual(allowed, NOT_DETECTED_REWARD + TARGET_BONUS)

        # A blocked transition never reaches the database, so no bonus.
        blocked = transition_reward(
            DefenseOutcome.BLOCKED, False, "database"
        )
        self.assertEqual(blocked, BLOCKED_REWARD)

    def test_values_are_the_documented_ones(self):
        self.assertEqual(
            (BLOCKED_REWARD, DETECTED_REWARD, NOT_DETECTED_REWARD, TARGET_BONUS),
            (-5.0, -1.0, 1.0, 10.0),
        )


if __name__ == "__main__":
    unittest.main()
