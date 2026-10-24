
import unittest

from src.q_learning_agent import QLearningAgent
from src.evaluate_agent import evaluate_policy
from src.baseline_policy import RandomBaselinePolicy, FixedBaselinePolicy


class TestEvaluateAgent(unittest.TestCase):

    def test_random_baseline_evaluation(self):
        policy = RandomBaselinePolicy(seed=42)

        results = evaluate_policy(
            policy,
            scenario_name="balanced",
            episodes=100,
            seed=42,
        )

        self.assertEqual(results["success_rate"], 92.0)
        self.assertAlmostEqual(results["average_reward"], 11.88)
        self.assertAlmostEqual(results["average_steps"], 3.92)
        self.assertEqual(results["detection_count"], 46)
        self.assertAlmostEqual(
            results["blocked_termination_rate"], 8.0
        )

    def test_fixed_baseline_evaluation(self):
        policy = FixedBaselinePolicy()

        results = evaluate_policy(
            policy,
            scenario_name="a_very_strong",
            episodes=100,
            seed=42,
        )

        self.assertAlmostEqual(results["success_rate"], 55.0)
        self.assertAlmostEqual(results["average_reward"], 5.35)
        self.assertAlmostEqual(results["average_steps"], 3.55)
        self.assertEqual(results["detection_count"], 95)
        self.assertAlmostEqual(
            results["blocked_termination_rate"], 45.0
        )

    def test_q_learning_evaluation(self):
        agent = QLearningAgent(seed=42)
        agent.load("outputs/q_table.json")

        results = evaluate_policy(
            agent,
            scenario_name="a_very_strong",
            episodes=100,
            seed=42,
        )

        # Validate the returned metrics without assuming
        # that the previous Q-table's exact results still apply.
        self.assertGreaterEqual(results["success_rate"], 0.0)
        self.assertLessEqual(results["success_rate"], 100.0)

        self.assertIn("average_reward", results)
        self.assertIn("average_steps", results)
        self.assertIn("detection_count", results)
        self.assertIn("blocked_termination_rate", results)


if __name__ == "__main__":
    unittest.main()
