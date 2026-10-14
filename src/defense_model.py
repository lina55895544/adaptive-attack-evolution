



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
