"""Closed-loop behaviour: blocking, attempts, persistence and state keys."""

import unittest

from src.defense_model import DefenseOutcome, evaluate_event
from src.q_learning_agent import QLearningAgent
from src.rewards import transition_reward
from src.simulation_environment import SimulationEnvironment


def always(outcome):
    """Defense stub that returns the same outcome for every transition."""

    def decide(sensor_id=None):
        return evaluate_event(outcome, sensor_id)

    return decide


class TestBlockedTransitions(unittest.TestCase):

    def setUp(self):
        self.env = SimulationEnvironment(
            max_steps=10,
            scenario_name="balanced",
            seed=1,
        )
        self.env.reset()

    def test_blocked_transition_does_not_reach_destination(self):
        self.env.defense.decide = always(DefenseOutcome.NOT_DETECTED)
        self.env.step("internet")
        self.env.step("web_server")

        self.env.defense.decide = always(DefenseOutcome.BLOCKED)
        state, result = self.env.step("server_b")

        self.assertFalse(result.transition_allowed)
        self.assertEqual(state.current_node, "web_server")
        self.assertEqual(self.env.event_log[-1]["to_node"], "server_b")
        self.assertEqual(state.previous_outcome, "BLOCKED")
        self.assertEqual(state.steps, 3)

    def test_blocked_attempt_stays_active_until_safety_cap(self):
        self.env.defense.decide = always(DefenseOutcome.NOT_DETECTED)
        self.env.step("internet")
        self.env.step("web_server")

        self.env.defense.decide = always(DefenseOutcome.BLOCKED)
        state, _ = self.env.step("internal_server")

        self.assertEqual(state.episode_status, "active")
        self.assertEqual(state.terminal_reason, "")
        self.assertEqual(self.env.available_actions(), ["internal_server", "server_b"])
        self.assertEqual(state.current_node, "web_server")

    def test_detected_transition_is_allowed(self):
        self.env.defense.decide = always(DefenseOutcome.DETECTED)

        state, result = self.env.step("internet")

        self.assertTrue(result.transition_allowed)
        self.assertEqual(state.current_node, "internet")
        self.assertEqual(state.episode_status, "active")

    def test_database_reached_is_recorded(self):
        self.env.defense.decide = always(DefenseOutcome.NOT_DETECTED)
        self.env.step("internet")
        self.env.step("web_server")
        self.env.step("internal_server")
        state, _ = self.env.step("database")

        self.assertEqual(state.terminal_reason, "reached_database")

    def test_new_attempt_can_start_after_block(self):
        self.env.defense.decide = always(DefenseOutcome.BLOCKED)
        self.env.step("internet")

        fresh = SimulationEnvironment(
            max_steps=10,
            scenario_name="balanced",
            seed=2,
        )
        state = fresh.reset()

        self.assertEqual(state.current_node, "attacker")
        self.assertEqual(state.episode_status, "active")
        self.assertEqual(state.terminal_reason, "")
        self.assertEqual(fresh.available_actions(), ["internet"])


class TestPersistenceAcrossAttempts(unittest.TestCase):

    def test_q_table_survives_environment_reset(self):
        agent = QLearningAgent(seed=3)

        env = SimulationEnvironment(scenario_name="balanced", seed=3)
        state = env.reset()
        env.defense.decide = always(DefenseOutcome.BLOCKED)

        key = agent.state_key(state)
        agent.update(key, "internet", -5.0, key, [], done=True)
        before = dict(agent.q_table)

        SimulationEnvironment(scenario_name="balanced", seed=4).reset()

        self.assertEqual(agent.q_table, before)

    def test_feedback_from_previous_attempt_reaches_next_decision(self):
        agent = QLearningAgent(
            alpha=0.1, gamma=0.95, epsilon=0.0, epsilon_min=0.0, seed=5,
        )

        env = SimulationEnvironment(scenario_name="balanced", seed=5)
        state = env.reset()
        env.defense.decide = always(DefenseOutcome.NOT_DETECTED)
        state, _ = env.step("internet")
        state, _ = env.step("web_server")

        route_key = agent.state_key(state)
        actions = ["internal_server", "server_b"]
        agent.q_table[(route_key, "server_b")] = 2.5
        agent.q_table[(route_key, "internal_server")] = 2.0

        # Attempt 1: server_b is blocked.
        env.defense.decide = always(DefenseOutcome.BLOCKED)
        _, result = env.step("server_b")
        reward = transition_reward(result.outcome, result.transition_allowed,
                                   "server_b")
        agent.update(route_key, "server_b", reward, route_key, [], done=True)

        # Attempt 2 starts from a fresh environment, same state key.
        fresh = SimulationEnvironment(scenario_name="balanced", seed=6)
        state2 = fresh.reset()
        fresh.defense.decide = always(DefenseOutcome.NOT_DETECTED)
        state2, _ = fresh.step("internet")
        state2, _ = fresh.step("web_server")

        q_values = agent.get_q_values(state2, actions)
        self.assertEqual(agent.select_action(state2, actions, training=False),
                         "internal_server")
        self.assertLess(q_values["server_b"], q_values["internal_server"])


class TestStateKeyConsistency(unittest.TestCase):

    def test_same_state_gives_same_key_for_every_caller(self):
        env = SimulationEnvironment(scenario_name="weak_both", seed=1)
        state = env.reset()
        env.defense.decide = always(DefenseOutcome.NOT_DETECTED)
        state, _ = env.step("internet")
        state, _ = env.step("web_server")

        agent = QLearningAgent(seed=1)
        tuple_key = ("weak_both", "web_server", False, 2)

        self.assertEqual(agent.state_key(state), tuple_key)
        self.assertEqual(agent.state_key(tuple_key), tuple_key)

    def test_scenarios_do_not_share_keys(self):
        agent = QLearningAgent(seed=1)

        key_a = agent.state_key(("a_strong_b_weak", "web_server",
                                 "NOT_DETECTED", 2))
        key_b = agent.state_key(("balanced", "web_server",
                                 "NOT_DETECTED", 2))

        self.assertNotEqual(key_a, key_b)


if __name__ == "__main__":
    unittest.main()
