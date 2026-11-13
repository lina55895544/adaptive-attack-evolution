
"""Defense scenarios for training and for held-out testing.

The probability values are an initial proposal. The team (together with the
Evaluation owner) should confirm them BEFORE any experiment is run.
"""

from dataclasses import dataclass

from src.defense_model import DefenseModel, SensorProfile
from src.network_model import TOPOLOGY_V3_FAMILY


@dataclass(frozen=True)
class DefenseScenario:
    name: str
    split: str  # "train" or "test"
    sensors: dict
    detection_boost: float = 0.0
    description: str = ""


def _scenario(name, split, sensor_a, sensor_b, boost=0.0, description=""):
    return DefenseScenario(
        name=name,
        split=split,
        sensors={
            "Sensor A": SensorProfile(*sensor_a),
            "Sensor B": SensorProfile(*sensor_b),
        },
        detection_boost=boost,
        description=description,
    )


TRAIN_SCENARIOS = {
    s.name: s
    for s in [
        _scenario(
            "a_strong_b_weak", "train", (0.8, 0.3), (0.2, 0.1),
            description="Sensor A strong, Sensor B weak",
        ),
        _scenario(
            "b_strong_a_weak", "train", (0.2, 0.1), (0.8, 0.3),
            description="Sensor B strong, Sensor A weak",
        ),
        _scenario(
            "balanced", "train", (0.5, 0.2), (0.5, 0.2),
            description="Both sensors moderate",
        ),
    ]
}

TEST_SCENARIOS = {
    s.name: s
    for s in [
        _scenario(
            "a_very_strong", "test", (0.95, 0.5), (0.35, 0.15),
            description="Unseen values: Sensor A very strong",
        ),
        _scenario(
            "b_very_strong", "test", (0.35, 0.15), (0.95, 0.5),
            description="Unseen values: Sensor B very strong",
        ),
        _scenario(
            "weak_both", "test", (0.1, 0.05), (0.1, 0.05),
            description="Unseen values: both sensors weak",
        ),
        _scenario(
            "tightening", "test", (0.4, 0.2), (0.4, 0.2), boost=0.3,
            description="Detection probability rises after the first detection",
        ),
    ]
}

ALL_SCENARIOS = {**TRAIN_SCENARIOS, **TEST_SCENARIOS}


def get_scenario(name):
    if name not in ALL_SCENARIOS:
        raise ValueError(f"Unknown scenario: {name}")

    return ALL_SCENARIOS[name]


def build_defense(name, seed=None, topology_id="aae_v1", sensor_c_enabled=False,
                  sensor_c_detect_prob=0.5, sensor_c_block_prob=0.2):
    scenario = get_scenario(name)
    sensors = dict(scenario.sensors)
    disabled_sensors = set()
    if topology_id in TOPOLOGY_V3_FAMILY:
        if sensor_c_enabled:
            sensors["Sensor C"] = SensorProfile(sensor_c_detect_prob, sensor_c_block_prob)
        else:
            disabled_sensors.add("Sensor C")

    return DefenseModel(
        sensors=sensors,
        seed=seed,
        detection_boost=scenario.detection_boost,
        disabled_sensors=disabled_sensors,
    )
