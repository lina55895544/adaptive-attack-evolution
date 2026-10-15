

import tempfile
from pathlib import Path
import unittest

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
        agent = QLearningAgent(
            alpha=0.1,
            gamma=0.95,
        )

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
        import tempfile
        from pathlib import Path

        agent = QLearningAgent(seed=42)
        state = ("web_server", "DETECTED", 7)
        agent.q_table[(state, "internal_server")] = 12.5

        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "q_table.json"
            agent.save(path)

            loaded_agent = QLearningAgent(seed=42)
            loaded_agent.load(path)

            self.assertEqual(
                loaded_agent.q_table,
                agent.q_table,
            )




if __name__ == "__main__":
    unittest.main()



