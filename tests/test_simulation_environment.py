
import unittest
from unittest.mock import patch

from src.simulation_environment import SimulationEnvironment
from src.defense_model import DefenseOutcome, evaluate_event


class TestSimulationEnvironment(unittest.TestCase):

    def setUp(self):
        self.env = SimulationEnvironment(max_steps=10, seed=42)
        self.env.reset()

    def test_reset_starts_at_attacker(self):
        self.assertEqual(self.env.state.current_node, "attacker")
        self.assertEqual(self.env.state.episode_status, "active")

    def test_available_actions_follow_graph(self):
        self.assertEqual(
            self.env.available_actions(),
            ["internet"],
        )

    @patch("src.simulation_environment.build_defense")
    def test_allowed_transition_is_recorded(self, mock_build_defense):
        # The environment already creates its defense in __init__,
        # so set the mock result directly on the active defense.
        self.env.defense.decide = lambda sensor_id: evaluate_event(
            DefenseOutcome.NOT_DETECTED
        )

        state, result = self.env.step("internet")

        self.assertEqual(state.current_node, "internet")
        self.assertEqual(len(self.env.event_log), 1)
        self.assertTrue(result.transition_allowed)
        self.assertEqual(
            self.env.event_log[0]["to_node"],
            "internet",
        )

    def test_invalid_transition_is_rejected(self):
        with self.assertRaises(ValueError):
            self.env.step("database")

    def test_blocked_transition_stays_at_source_and_attempt_continues(self):
        self.env.defense.decide = lambda sensor_id: evaluate_event(
            DefenseOutcome.BLOCKED,
            sensor_id,
        )

        state, result = self.env.step("internet")

        self.assertFalse(result.transition_allowed)
        self.assertEqual(state.current_node, "attacker")
        self.assertEqual(state.episode_status, "active")
        self.assertEqual(state.decision_count, 1)
        self.assertEqual(state.progress_steps, 0)
        self.assertEqual(self.env.available_actions(), ["internet"])

    def test_database_terminates_episode(self):
        self.env.defense.decide = lambda sensor_id: evaluate_event(
            DefenseOutcome.NOT_DETECTED
        )

        self.env.step("internet")
        self.env.step("web_server")
        self.env.step("internal_server")
        state, _ = self.env.step("database")

        self.assertEqual(state.current_node, "database")
        self.assertEqual(state.episode_status, "terminated")

    def test_step_requires_reset(self):
        env = SimulationEnvironment(seed=42)

        with self.assertRaises(RuntimeError):
            env.step("internet")

    def test_safety_cap_terminates_and_rejects_later_decisions(self):
        self.env = SimulationEnvironment(max_decisions=1, seed=42)
        self.env.reset()
        self.env.defense.decide = lambda sensor_id: evaluate_event(
            DefenseOutcome.BLOCKED,
            sensor_id,
        )
        self.env.step("internet")
        self.assertEqual(self.env.state.terminal_reason, "max_decisions")

        with self.assertRaises(RuntimeError):
            self.env.step("internet")


if __name__ == "__main__":
    unittest.main()
