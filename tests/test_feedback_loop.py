
import unittest

from src.q_learning_agent import QLearningAgent


class TestFeedbackLoop(unittest.TestCase):
    def test_agent_uses_previous_defense_outcome(self):
        agent = QLearningAgent(
            epsilon=0.0,
            epsilon_min=0.0,
            seed=42,
        )

        actions = ["internal_server", "server_b"]

        detected_state = (
            "balanced",
            "web_server",
            "DETECTED",
            2,
        )
        undetected_state = (
            "balanced",
            "web_server",
            "NOT_DETECTED",
            2,
        )

        # Simulate learned preferences for two different feedback states.
        agent.q_table[(detected_state, "server_b")] = 8.0
        agent.q_table[(detected_state, "internal_server")] = 2.0

        agent.q_table[(undetected_state, "internal_server")] = 7.0
        agent.q_table[(undetected_state, "server_b")] = 3.0

        detected_action = agent.select_action(
            detected_state,
            actions,
            training=False,
        )
        undetected_action = agent.select_action(
            undetected_state,
            actions,
            training=False,
        )

        self.assertEqual(detected_action, "server_b")
        self.assertEqual(undetected_action, "internal_server")
        self.assertNotEqual(detected_action, undetected_action)


if __name__ == "__main__":
    unittest.main()
