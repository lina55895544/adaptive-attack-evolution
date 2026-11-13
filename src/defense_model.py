import random
from dataclasses import dataclass
from enum import Enum


class DefenseOutcome(Enum):
    DETECTED = "DETECTED"
    BLOCKED = "BLOCKED"
    NOT_DETECTED = "NOT_DETECTED"


@dataclass
class DefenseResult:
    outcome: DefenseOutcome
    detected: bool
    transition_allowed: bool
    sensor_id: str | None
    episode_status: str = "active"


def evaluate_event(
    outcome: DefenseOutcome,
    sensor_id: str | None = None,
) -> DefenseResult:
    """Generate a deterministic defense result for the simulation."""

    if outcome == DefenseOutcome.DETECTED:
        return DefenseResult(
            outcome=outcome,
            detected=True,
            transition_allowed=True,
            sensor_id=sensor_id,
        )

    if outcome == DefenseOutcome.BLOCKED:
        return DefenseResult(
            outcome=outcome,
            detected=True,
            transition_allowed=False,
            sensor_id=sensor_id,
        )

    if outcome == DefenseOutcome.NOT_DETECTED:
        return DefenseResult(
            outcome=outcome,
            detected=False,
            transition_allowed=True,
            sensor_id=sensor_id,
        )

    raise ValueError(f"Unsupported defense outcome: {outcome}")


@dataclass(frozen=True)
class SensorProfile:
    """Probabilistic behavior of one simulated sensor."""

    detect_prob: float
    block_prob: float

    def __post_init__(self):
        for name, value in (
            ("detect_prob", self.detect_prob),
            ("block_prob", self.block_prob),
        ):
            if not 0.0 <= value <= 1.0:
                raise ValueError(f"{name} must be between 0 and 1")


class DefenseModel:
    """Decides the defense outcome of a transition."""

    def __init__(self, sensors, seed=None, detection_boost=0.0, disabled_sensors=()):
        if not 0.0 <= detection_boost <= 1.0:
            raise ValueError("detection_boost must be between 0 and 1")

        self.sensors = dict(sensors)
        self.disabled_sensors = set(disabled_sensors)
        self.detection_boost = detection_boost
        self._rng = random.Random(seed)
        self._boost_active = False

    def reset(self, seed=None):
        self._boost_active = False

        if seed is not None:
            self._rng = random.Random(seed)

    def effective_detect_prob(self, sensor_id):
        if sensor_id in self.disabled_sensors or sensor_id not in self.sensors:
            return 0.0
        base = self.sensors[sensor_id].detect_prob

        if self._boost_active:
            return min(1.0, base + self.detection_boost)

        return base

    def effective_block_prob(self, sensor_id):
        if sensor_id in self.disabled_sensors or sensor_id not in self.sensors:
            return 0.0
        return self.sensors[sensor_id].block_prob

    def decide(self, sensor_id=None):
        detect_roll = self._rng.random()
        block_roll = self._rng.random()

        if sensor_id is None:
            return evaluate_event(DefenseOutcome.NOT_DETECTED)

        if sensor_id in self.disabled_sensors:
            return evaluate_event(DefenseOutcome.NOT_DETECTED, sensor_id=sensor_id)

        if sensor_id not in self.sensors:
            raise ValueError(f"Unknown sensor: {sensor_id}")

        if detect_roll >= self.effective_detect_prob(sensor_id):
            return evaluate_event(
                DefenseOutcome.NOT_DETECTED,
                sensor_id=sensor_id,
            )

        self._boost_active = True

        if block_roll < self.effective_block_prob(sensor_id):
            return evaluate_event(DefenseOutcome.BLOCKED, sensor_id)

        return evaluate_event(DefenseOutcome.DETECTED, sensor_id)
