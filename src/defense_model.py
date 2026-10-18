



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
