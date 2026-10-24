
import tempfile
from pathlib import Path
import unittest
from dataclasses import dataclass

from src.q_learning_agent import QLearningAgent


class TestQLearningAgent(unittest.TestCase):

    def test_action_is_allowed(self):
        agent = QLearningAgent(epsilon=1.0, seed=42)
        actions = ["internal_server", "server_b"]

        for _ in range(20):
            action = agent.select_action(
                ("web_server", "NONE", 10),
                actions,
            )
            self.assertIn(action, actions)

    def test_q_value_update(self):
        agent = QLearningAgent(
            alpha=0.1,
            gamma=0.95,
            epsilon=0.0,
            epsilon_min=0.0,
        )

        state = ("web_server", "NONE", 10)
        next_state = ("internal_server", "DETECTED", 9)
        agent.q_table[(next_state, "database")] = 20.0

        new_q = agent.update(
            state=state,
            action="internal_server",
            reward=10.0,
            next_state=next_state,
            next_available_actions=["database"],
            done=False,
        )

        expected = 0.1 * (10.0 + 0.95 * 20.0)

        self.assertAlmostEqual(new_q, expected)
        self.assertAlmostEqual(
            agent.q_table[(state, "internal_server")],
            expected,
        )

    def test_terminal_state_has_no_future_reward(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.95)

        state = ("web_server", "NONE", 10)
        next_state = ("database", "NOT_DETECTED", 9)

        new_q = agent.update(
            state=state,
            action="internal_server",
            reward=10.0,
            next_state=next_state,
            next_available_actions=["database"],
            done=True,
        )

        self.assertAlmostEqual(new_q, 1.0)

    def test_epsilon_decay_respects_minimum(self):
        agent = QLearningAgent(
            epsilon=0.1,
            epsilon_min=0.05,
            epsilon_decay=0.5,
        )

        agent.decay_epsilon()
        self.assertAlmostEqual(agent.epsilon, 0.05)

        agent.decay_epsilon()
        self.assertAlmostEqual(agent.epsilon, 0.05)

    def test_save_and_load_q_table(self):
        agent = QLearningAgent(seed=42)
        state = ("web_server", "DETECTED", 7)
        agent.q_table[(state, "internal_server")] = 12.5

        # Also verify that scenario-aware states can be saved and loaded.
        scenario_state = (
            "a_strong_b_weak",
            "web_server",
            "NOT_DETECTED",
            2,
        )
        agent.q_table[(scenario_state, "server_b")] = 5.0

        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "q_table.json"
            agent.save(path)

            loaded_agent = QLearningAgent(seed=42)
            loaded_agent.load(path)

            self.assertEqual(loaded_agent.q_table, agent.q_table)

    def test_get_q_values(self):
        agent = QLearningAgent(seed=42)
        state = ("web_server", "DETECTED", 7)

        agent.q_table[(state, "internal_server")] = 5.0
        agent.q_table[(state, "server_b")] = 2.0

        q_values = agent.get_q_values(
            state,
            ["internal_server", "server_b"],
        )

        self.assertEqual(
            q_values,
            {
                "internal_server": 5.0,
                "server_b": 2.0,
            },
        )

    def test_select_action_with_simulation_state(self):
        @dataclass
        class MockSimulationState:
            current_node: str
            previous_outcome: str
            episode_status: str
            steps: int
            scenario_name: str = "balanced"

        agent = QLearningAgent(
            epsilon=0.0,
            epsilon_min=0.0,
            seed=42,
        )

        state = MockSimulationState(
            current_node="web_server",
            previous_outcome="NONE",
            episode_status="active",
            steps=2,
            scenario_name="balanced",
        )

        state_key = ("balanced", "web_server", "NONE", 2)
        agent.q_table[(state_key, "server_b")] = 5.0
        agent.q_table[(state_key, "internal_server")] = 1.0

        action = agent.select_action(
            state,
            ["internal_server", "server_b"],
            training=False,
        )

        self.assertEqual(action, "server_b")

    def test_different_scenarios_have_different_state_keys(self):
        agent = QLearningAgent(seed=42)

        state_a = (
            "a_strong_b_weak",
            "web_server",
            "NOT_DETECTED",
            2,
        )
        state_b = (
            "b_strong_a_weak",
            "web_server",
            "NOT_DETECTED",
            2,
        )

        agent.q_table[(state_a, "server_b")] = 8.0
        agent.q_table[(state_b, "internal_server")] = 7.0

        self.assertNotEqual(state_a, state_b)
        self.assertEqual(
            agent.get_q_values(
                state_a,
                ["internal_server", "server_b"],
            ),
            {"internal_server": 0.0, "server_b": 8.0},
        )
        self.assertEqual(
            agent.get_q_values(
                state_b,
                ["internal_server", "server_b"],
            ),
            {"internal_server": 7.0, "server_b": 0.0},
        )


if __name__ == "__main__":
    unittest.main()
