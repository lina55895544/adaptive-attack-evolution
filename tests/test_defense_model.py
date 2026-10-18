
import unittest

from dataclasses import FrozenInstanceError

from src.defense_model import DefenseOutcome, SensorProfile, evaluate_event

class TestDefenseModel(unittest.TestCase):

    def test_detected_event(self):
        result = evaluate_event(
            DefenseOutcome.DETECTED,
            sensor_id="Sensor A",
        )

        self.assertTrue(result.detected)
        self.assertTrue(result.transition_allowed)
        self.assertEqual(result.sensor_id, "Sensor A")

    def test_blocked_event(self):
        result = evaluate_event(
            DefenseOutcome.BLOCKED,
            sensor_id="Sensor B",
        )

        self.assertTrue(result.detected)
        self.assertFalse(result.transition_allowed)
        self.assertEqual(result.sensor_id, "Sensor B")

    def test_not_detected_event(self):
        result = evaluate_event(DefenseOutcome.NOT_DETECTED)

        self.assertFalse(result.detected)
        self.assertTrue(result.transition_allowed)
        self.assertIsNone(result.sensor_id)

    def test_result_contains_outcome(self):
        result = evaluate_event(DefenseOutcome.DETECTED)

        self.assertEqual(result.outcome, DefenseOutcome.DETECTED)


class TestSensorProfile(unittest.TestCase):

    def test_valid_profile_is_created(self):
        profile = SensorProfile(0.8, 0.3)

        self.assertEqual(profile.detect_prob, 0.8)
        self.assertEqual(profile.block_prob, 0.3)

    def test_boundary_values_are_allowed(self):
        SensorProfile(0.0, 0.0)
        SensorProfile(1.0, 1.0)

    def test_invalid_probability_is_rejected(self):
        with self.assertRaises(ValueError):
            SensorProfile(1.5, 0.3)

        with self.assertRaises(ValueError):
            SensorProfile(0.5, -0.1)

    def test_profile_is_immutable(self):
        profile = SensorProfile(0.8, 0.3)

        with self.assertRaises(FrozenInstanceError):
            profile.detect_prob = 0.1

            
if __name__ == "__main__":
    unittest.main()
