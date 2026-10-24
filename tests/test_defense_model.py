
import unittest

from dataclasses import FrozenInstanceError

from src.defense_model import (
    DefenseModel,
    DefenseOutcome,
    SensorProfile,
    evaluate_event,
)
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
        result = evaluate_event(
            DefenseOutcome.NOT_DETECTED,
            sensor_id="Sensor A",
    )

        self.assertFalse(result.detected)
        self.assertTrue(result.transition_allowed)
        self.assertEqual(result.sensor_id, "Sensor A")



    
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

def make_model(detect, block, seed=0):
    return DefenseModel(
        {"Sensor A": SensorProfile(detect, block)},
        seed=seed,
    )


def make_model(detect, block, seed=0, boost=0.0):
    return DefenseModel(
        {"Sensor A": SensorProfile(detect, block)},
        seed=seed,
        detection_boost=boost,
    )

class TestDefenseModelDecisions(unittest.TestCase):

    def test_no_sensor_is_not_detected(self):
        model = make_model(1.0, 1.0)

        result = model.decide(None)

        self.assertEqual(result.outcome, DefenseOutcome.NOT_DETECTED)
        self.assertIsNone(result.sensor_id)

    def test_unknown_sensor_is_rejected(self):
        model = make_model(0.5, 0.5)

        with self.assertRaises(ValueError):
            model.decide("Sensor Z")

    def test_certain_detection_and_block_gives_blocked(self):
        model = make_model(1.0, 1.0)

        for _ in range(20):
            result = model.decide("Sensor A")
            self.assertEqual(result.outcome, DefenseOutcome.BLOCKED)
            self.assertFalse(result.transition_allowed)

    def test_certain_detection_without_block_gives_detected(self):
        model = make_model(1.0, 0.0)

        for _ in range(20):
            result = model.decide("Sensor A")
            self.assertEqual(result.outcome, DefenseOutcome.DETECTED)
            self.assertTrue(result.transition_allowed)

    def test_zero_detection_gives_not_detected(self):
        model = make_model(0.0, 1.0)

        for _ in range(20):
            result = model.decide("Sensor A")
            self.assertEqual(result.outcome, DefenseOutcome.NOT_DETECTED)
            self.assertEqual(result.sensor_id, "Sensor A")

    def test_same_seed_gives_same_decisions(self):
        first = make_model(0.5, 0.5, seed=7)
        second = make_model(0.5, 0.5, seed=7)

        outcomes_first = [first.decide("Sensor A").outcome for _ in range(30)]
        outcomes_second = [second.decide("Sensor A").outcome for _ in range(30)]

        self.assertEqual(outcomes_first, outcomes_second)

    def test_reset_with_seed_repeats_decisions(self):
        model = make_model(0.5, 0.5, seed=3)

        before = [model.decide("Sensor A").outcome for _ in range(30)]
        model.reset(seed=3)
        after = [model.decide("Sensor A").outcome for _ in range(30)]

        self.assertEqual(before, after)


class TestDetectionBoost(unittest.TestCase):

    def detect_once(self, model):
        for _ in range(200):
            if model.decide("Sensor A").detected:
                return

        self.fail("No detection happened in 200 tries")

    def test_invalid_boost_is_rejected(self):
        with self.assertRaises(ValueError):
            make_model(0.5, 0.5, boost=1.5)

        with self.assertRaises(ValueError):
            make_model(0.5, 0.5, boost=-0.1)

    def test_no_boost_before_first_detection(self):
        model = make_model(0.4, 0.0, boost=0.3)

        self.assertAlmostEqual(model.effective_detect_prob("Sensor A"), 0.4)

    def test_boost_applies_after_detection(self):
        model = make_model(0.4, 0.0, boost=0.3)

        self.detect_once(model)

        self.assertAlmostEqual(model.effective_detect_prob("Sensor A"), 0.7)

    def test_boost_is_capped_at_one(self):
        model = make_model(0.9, 0.0, boost=0.5)

        self.detect_once(model)

        self.assertEqual(model.effective_detect_prob("Sensor A"), 1.0)

    def test_reset_clears_boost(self):
        model = make_model(0.4, 0.0, boost=0.3)
        self.detect_once(model)

        model.reset()

        self.assertAlmostEqual(model.effective_detect_prob("Sensor A"), 0.4)

    def test_default_boost_changes_nothing(self):
        model = make_model(0.4, 0.0)

        self.detect_once(model)

        self.assertAlmostEqual(model.effective_detect_prob("Sensor A"), 0.4)


if __name__ == "__main__":
    unittest.main()