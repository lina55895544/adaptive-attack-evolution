
import json
import tempfile
from pathlib import Path
import unittest
from dataclasses import dataclass

from src.q_learning_agent import ANY_SCENARIO, QLearningAgent
from src.simulation_environment import SimulationEnvironment


ACTIONS = ["internal_server", "server_b"]


class TestQLearningAgent(unittest.TestCase):

    def test_action_is_allowed(self):
        agent = QLearningAgent(epsilon=1.0, seed=42)
        state = ("balanced", "web_server", "NOT_DETECTED", 2)

        for _ in range(20):
            action = agent.select_action(state, ACTIONS)
            self.assertIn(action, ACTIONS)

    def test_q_value_update_non_terminal_uses_next_max(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.95, epsilon=0.0, epsilon_min=0.0)

        state = ("balanced", "web_server", "NOT_DETECTED", 2)
        next_state = ("balanced", "internal_server", "DETECTED", 3)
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
            agent.q_table[(agent.state_key(state), "internal_server")],
            expected,
        )

    def test_terminal_update_ignores_future_values(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.95)

        state = ("balanced", "web_server", "NOT_DETECTED", 2)
        blocked_state = ("balanced", "web_server", "BLOCKED", 3)
        # A large future value that a terminal update must not use.
        agent.q_table[(blocked_state, "database")] = 100.0

        new_q = agent.update(
            state=state,
            action="server_b",
            reward=-5.0,
            next_state=blocked_state,
            next_available_actions=["database"],
            done=True,
        )

        # target = reward only: 0 + 0.1 * (-5 - 0) = -0.5
        self.assertAlmostEqual(new_q, -0.5)

    def test_terminal_state_has_no_future_reward(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.95)

        state = ("balanced", "internal_server", "DETECTED", 3)
        next_state = ("balanced", "database", "NOT_DETECTED", 4)

        new_q = agent.update(
            state=state,
            action="database",
            reward=10.0,
            next_state=next_state,
            next_available_actions=[],
            done=True,
        )

        self.assertAlmostEqual(new_q, 1.0)

    def test_update_applies_once_per_call(self):
        agent = QLearningAgent(alpha=0.5, gamma=0.0)
        state = ("balanced", "web_server", "NOT_DETECTED", 2)

        agent.update(state, "server_b", 4.0, state, [], done=True)
        agent.update(state, "server_b", 4.0, state, [], done=True)

        # Two separate calls: 2.0 after the first, then 2.0 + 0.5*(4-2) = 3.0
        self.assertAlmostEqual(
            agent.q_table[(agent.state_key(state), "server_b")], 3.0
        )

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
        scenario_state = (
            "a_strong_b_weak",
            "web_server",
            "NOT_DETECTED",
            2,
        )
        agent.q_table[(scenario_state, "server_b")] = 5.0
        agent.q_table[(("balanced", "attacker", "NONE", 0), "internet")] = 1.5

        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "q_table.json"
            agent.save(path)

            loaded_agent = QLearningAgent(seed=42)
            loaded_agent.load(path)

            self.assertEqual(loaded_agent.q_table, agent.q_table)

    def test_load_rejects_legacy_three_field_states(self):
        legacy = [
            {"state": ["web_server", "NONE", 10], "action": "server_b",
             "value": 1.0},
        ]

        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "legacy.json"
            path.write_text(json.dumps(legacy), encoding="utf-8")

            with self.assertRaises(ValueError):
                QLearningAgent().load(path)

    def test_get_q_values(self):
        agent = QLearningAgent(seed=42)
        state = ("balanced", "web_server", "DETECTED", 2)

        agent.q_table[(state, "internal_server")] = 5.0
        agent.q_table[(state, "server_b")] = 2.0

        q_values = agent.get_q_values(state, ACTIONS)

        self.assertEqual(q_values, {"internal_server": 5.0, "server_b": 2.0})

    def test_select_action_with_simulation_state(self):
        @dataclass
        class MockSimulationState:
            current_node: str
            previous_outcome: str
            episode_status: str
            steps: int
            scenario_name: str = "balanced"
            defense_mode: bool = False
            progress_steps: int = 2

        agent = QLearningAgent(epsilon=0.0, epsilon_min=0.0, seed=42)

        state = MockSimulationState(
            current_node="web_server",
            previous_outcome="NOT_DETECTED",
            episode_status="active",
            steps=2,
            scenario_name="balanced",
        )

        state_key = ("balanced", "web_server", False, 2)
        agent.q_table[(state_key, "server_b")] = 5.0
        agent.q_table[(state_key, "internal_server")] = 1.0

        action = agent.select_action(state, ACTIONS, training=False)

        self.assertEqual(action, "server_b")

    def test_state_key_from_live_simulation_matches_tuple(self):
        env = SimulationEnvironment(scenario_name="balanced", seed=1)
        state = env.reset()
        state, _ = env.step("internet")
        state, _ = env.step("web_server")

        agent = QLearningAgent(seed=1)

        self.assertEqual(
            agent.state_key(state),
            ("balanced", "web_server", False, 2),
        )

    def test_different_scenarios_have_different_state_keys(self):
        agent = QLearningAgent(seed=42)

        state_a = ("a_strong_b_weak", "web_server", "NOT_DETECTED", 2)
        state_b = ("b_strong_a_weak", "web_server", "NOT_DETECTED", 2)

        agent.q_table[(state_a, "server_b")] = 8.0
        agent.q_table[(state_b, "internal_server")] = 7.0

        self.assertEqual(
            agent.get_q_values(state_a, ACTIONS),
            {"internal_server": 0.0, "server_b": 8.0},
        )
        self.assertEqual(
            agent.get_q_values(state_b, ACTIONS),
            {"internal_server": 7.0, "server_b": 0.0},
        )

    def test_scenario_agnostic_agent_shares_values(self):
        agent = QLearningAgent(seed=42, scenario_aware=False)

        state_a = ("a_strong_b_weak", "web_server", "NOT_DETECTED", 2)
        state_b = ("b_strong_a_weak", "web_server", "NOT_DETECTED", 2)

        agent.update(state_a, "server_b", 10.0, state_a, [], done=True)

        self.assertEqual(
            agent.get_q_values(state_b, ACTIONS)["server_b"],
            agent.get_q_values(state_a, ACTIONS)["server_b"],
        )
        self.assertIn(
            (ANY_SCENARIO, "web_server", "NOT_DETECTED", 2),
            {key[0] for key in agent.q_table},
        )

    def test_malformed_state_is_rejected(self):
        agent = QLearningAgent(seed=42)

        with self.assertRaises(ValueError):
            agent.get_q_values(("web_server", "NONE", 10), ACTIONS)


if __name__ == "__main__":
    unittest.main()
