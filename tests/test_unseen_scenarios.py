import csv
import tempfile
import unittest
from pathlib import Path

from src.evaluate_agent import TEST_SCENARIOS, run_full_evaluation
from src.q_learning_agent import QLearningAgent
from src.scenarios import TEST_SCENARIOS as HELD_OUT


TRAINED_TABLE = "outputs/training_multiscenario/q_table.json"


class TestHeldOutScenarios(unittest.TestCase):

    def test_evaluation_uses_held_out_scenarios(self):
        self.assertEqual(set(TEST_SCENARIOS), set(HELD_OUT))

    def test_held_out_scenarios_are_not_training_scenarios(self):
        from src.scenarios import TRAIN_SCENARIOS

        self.assertFalse(set(TEST_SCENARIOS) & set(TRAIN_SCENARIOS))

    def test_scenario_aware_table_has_no_held_out_entries(self):
        # With scenario-aware keys, held-out scenarios have no learned values,
        # so the scenario-aware policy falls back to uniform tie-breaking.
        agent = QLearningAgent(seed=42)
        agent.load(TRAINED_TABLE)

        trained_scenarios = {key[0][0] for key in agent.q_table}

        self.assertFalse(trained_scenarios & set(TEST_SCENARIOS))

    def test_full_evaluation_covers_every_held_out_scenario(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            run_full_evaluation(
                q_table_path=TRAINED_TABLE,
                output_dir=temp_dir,
                episodes=3,
                seed=123,
            )

            with (Path(temp_dir) / "evaluation_results.csv").open(
                encoding="utf-8", newline=""
            ) as file:
                rows = list(csv.DictReader(file))

        self.assertEqual(
            {row["scenario"] for row in rows},
            set(TEST_SCENARIOS),
        )
        self.assertTrue(all(row["seed"] == "123" for row in rows))


if __name__ == "__main__":
    unittest.main()
