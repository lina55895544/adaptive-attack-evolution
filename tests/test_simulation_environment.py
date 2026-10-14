


import unittest

from src.simulation_environment import SimulationEnvironment
from src.defense_model import DefenseOutcome


class TestSimulationEnvironment(unittest.TestCase):

    def setUp(self):
        self.env = SimulationEnvironment(max_steps=10)
        self.env.reset()

    def test_reset_starts_at_attacker(self):
        self.assertEqual(self.env.state.current_node, "attacker")
        self.assertEqual(self.env.state.episode_status, "active")

    def test_available_actions_follow_graph(self):
        self.assertEqual(
            self.env.available_actions(),
            ["internet"],
        )

    def test_allowed_transition_is_recorded(self):
        state, result = self.env.step(
            "internet",
            DefenseOutcome.NOT_DETECTED,
        )

        self.assertEqual(state.current_node, "internet")
        self.assertEqual(len(self.env.event_log), 1)
        self.assertTrue(result.transition_allowed)

    def test_invalid_transition_is_rejected(self):
        with self.assertRaises(ValueError):
            self.env.step(
                "database",
                DefenseOutcome.NOT_DETECTED,
            )

    def test_blocked_transition_terminates_episode(self):
        state, result = self.env.step(
            "internet",
            DefenseOutcome.BLOCKED,
        )

        self.assertFalse(result.transition_allowed)
        self.assertEqual(state.current_node, "attacker")
        self.assertEqual(state.episode_status, "terminated")

    def test_database_terminates_episode(self):
        self.env.step("internet", DefenseOutcome.NOT_DETECTED)
        self.env.step("web_server", DefenseOutcome.NOT_DETECTED)
        state, _ = self.env.step(
            "internal_server",
            DefenseOutcome.NOT_DETECTED,
        )
        state, _ = self.env.step(
            "database",
            DefenseOutcome.NOT_DETECTED,
        )

        self.assertEqual(state.current_node, "database")
        self.assertEqual(state.episode_status, "terminated")


if __name__ == "__main__":
    unittest.main()
