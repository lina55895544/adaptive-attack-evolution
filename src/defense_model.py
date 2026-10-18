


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
            sensor_id=None,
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

    def __init__(self, sensors, seed=None):
        self.sensors = dict(sensors)
        self._rng = random.Random(seed)

    def reset(self, seed=None):
        if seed is not None:
            self._rng = random.Random(seed)

    def decide(self, sensor_id=None):
        detect_roll = self._rng.random()
        block_roll = self._rng.random()

        if sensor_id is None:
            return evaluate_event(DefenseOutcome.NOT_DETECTED)

        if sensor_id not in self.sensors:
            raise ValueError(f"Unknown sensor: {sensor_id}")

        profile = self.sensors[sensor_id]

        if detect_roll >= profile.detect_prob:
            return evaluate_event(DefenseOutcome.NOT_DETECTED)

        if block_roll < profile.block_prob:
            return evaluate_event(DefenseOutcome.BLOCKED, sensor_id)

        return evaluate_event(DefenseOutcome.DETECTED, sensor_id)