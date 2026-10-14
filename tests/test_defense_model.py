
import unittest

from src.defense_model import DefenseOutcome, evaluate_event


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


if __name__ == "__main__":
    unittest.main()
