
import csv
import unittest

from src.q_learning_agent import QLearningAgent
from src.evaluate_agent import evaluate_policy, run_full_evaluation
from src.baseline_policy import RandomBaselinePolicy, FixedBaselinePolicy


TRAINED_TABLE = "outputs/training_multiscenario/q_table.json"


class TestEvaluateAgent(unittest.TestCase):

    def test_random_baseline_evaluation(self):
        # Exact values for a fixed seed. These guard the deterministic
        # simulation and the metric definitions.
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

    def test_q_learning_evaluation_returns_valid_metrics(self):
        agent = QLearningAgent(seed=42)
        agent.load(TRAINED_TABLE)

        results = evaluate_policy(
            agent,
            scenario_name="a_very_strong",
            episodes=100,
            seed=42,
        )

        self.assertGreaterEqual(results["success_rate"], 0.0)
        self.assertLessEqual(results["success_rate"], 100.0)
        self.assertIn("average_reward", results)
        self.assertIn("average_steps", results)
        self.assertIn("detection_count", results)
        self.assertIn("blocked_termination_rate", results)

    def test_evaluation_does_not_update_q_table(self):
        agent = QLearningAgent(seed=42)
        agent.load(TRAINED_TABLE)
        before = dict(agent.q_table)

        evaluate_policy(
            agent,
            scenario_name="weak_both",
            episodes=50,
            seed=42,
        )

        self.assertEqual(agent.q_table, before)

    def test_evaluation_is_reproducible_for_same_seed(self):
        agent = QLearningAgent(seed=42)
        agent.load(TRAINED_TABLE)

        first = evaluate_policy(agent, "tightening", episodes=30, seed=9)

        agent_again = QLearningAgent(seed=42)
        agent_again.load(TRAINED_TABLE)
        second = evaluate_policy(agent_again, "tightening", episodes=30, seed=9)

        self.assertEqual(first, second)

    def test_run_full_evaluation_writes_all_policies(self):
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as temp_dir:
            rows = run_full_evaluation(
                q_table_path=TRAINED_TABLE,
                output_dir=temp_dir,
                episodes=5,
                seed=42,
            )

            output_file = Path(temp_dir) / "evaluation_results.csv"
            with output_file.open(encoding="utf-8", newline="") as file:
                saved = list(csv.DictReader(file))

        self.assertEqual(len(rows), 4 * 3)
        self.assertEqual(len(saved), len(rows))
        self.assertEqual(
            {row["policy"] for row in saved},
            {"Q-learning", "Random", "Fixed"},
        )
        self.assertEqual(
            {row["scenario"] for row in saved},
            {"a_very_strong", "b_very_strong", "weak_both", "tightening"},
        )

    def test_missing_q_table_raises_clear_error(self):
        with self.assertRaises(FileNotFoundError):
            run_full_evaluation(
                q_table_path="outputs/does_not_exist/q_table.json",
                output_dir="unused",
                episodes=1,
            )


if __name__ == "__main__":
    unittest.main()
