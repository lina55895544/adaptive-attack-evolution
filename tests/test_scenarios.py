

import unittest

from src.defense_model import DefenseModel
from src.scenarios import (
    ALL_SCENARIOS,
    TEST_SCENARIOS,
    TRAIN_SCENARIOS,
    build_defense,
    get_scenario,
)

NETWORK_SENSORS = {"Sensor A", "Sensor B"}


def signature(scenario):
    return (
        tuple(sorted(
            (name, profile.detect_prob, profile.block_prob)
            for name, profile in scenario.sensors.items()
        )),
        scenario.detection_boost,
    )


class TestScenarios(unittest.TestCase):

    def test_train_and_test_names_are_disjoint(self):
        self.assertFalse(set(TRAIN_SCENARIOS) & set(TEST_SCENARIOS))

    def test_train_and_test_configurations_are_disjoint(self):
        train = {signature(s) for s in TRAIN_SCENARIOS.values()}
        test = {signature(s) for s in TEST_SCENARIOS.values()}

        self.assertFalse(train & test)

    def test_split_labels_match_group(self):
        for scenario in TRAIN_SCENARIOS.values():
            self.assertEqual(scenario.split, "train")

        for scenario in TEST_SCENARIOS.values():
            self.assertEqual(scenario.split, "test")

    def test_all_scenarios_cover_network_sensors(self):
        for scenario in ALL_SCENARIOS.values():
            self.assertEqual(set(scenario.sensors), NETWORK_SENSORS)

    def test_test_set_contains_tightening_scenario(self):
        self.assertTrue(
            any(s.detection_boost > 0 for s in TEST_SCENARIOS.values())
        )

    def test_unknown_scenario_is_rejected(self):
        with self.assertRaises(ValueError):
            get_scenario("does_not_exist")

    def test_build_defense_returns_model(self):
        self.assertIsInstance(build_defense("balanced", seed=1), DefenseModel)

    def test_build_defense_is_reproducible(self):
        first = build_defense("balanced", seed=5)
        second = build_defense("balanced", seed=5)

        outcomes_first = [first.decide("Sensor A").outcome for _ in range(50)]
        outcomes_second = [second.decide("Sensor A").outcome for _ in range(50)]

        self.assertEqual(outcomes_first, outcomes_second)


if __name__ == "__main__":
    unittest.main()