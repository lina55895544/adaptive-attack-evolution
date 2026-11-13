"""Scenario descriptions derived from the real scenario definitions.

Nothing here changes a scenario. Every value comes from ``src.scenarios``.

* ``split``: "training" for scenarios in ``TRAIN_SCENARIOS``, "held-out" for
  ``TEST_SCENARIOS``. Held-out means not used for training in the current
  experiments. It does not mean the scenario is unseen by any future run.
* ``route_sensitive``: the two sensors differ, so the route can change the
  outcome. ``route_invariant`` is the opposite case (identical sensors).
* ``expected_route``: the route whose guarding sensor has the lower configured
  block probability, P(detected) x P(blocked | detected). This is a property of
  the configuration only. It is not a learned result. None if the sensors tie.
"""

from src.scenarios import ALL_SCENARIOS, TEST_SCENARIOS, TRAIN_SCENARIOS
from src.network_model import TOPOLOGY_V3_FAMILY

ROUTE_OF_SENSOR = {"Sensor A": "internal_server", "Sensor B": "server_b"}


def _blocked(profile):
    return profile.detect_prob * profile.block_prob


def scenario_profile(name, topology_id="aae_v1"):
    if name not in ALL_SCENARIOS:
        raise ValueError(f"Unknown scenario: {name}")
    scenario = ALL_SCENARIOS[name]
    a, b = scenario.sensors["Sensor A"], scenario.sensors["Sensor B"]
    route_invariant = (a.detect_prob, a.block_prob) == (b.detect_prob, b.block_prob)

    route_of_sensor = (ROUTE_OF_SENSOR if topology_id == "aae_v1" else
                       {"Sensor A": "web_server", "Sensor B": "mail_server"})
    if _blocked(a) < _blocked(b):
        expected = route_of_sensor["Sensor A"]
    elif _blocked(b) < _blocked(a):
        expected = route_of_sensor["Sensor B"]
    else:
        expected = None

    if name in TRAIN_SCENARIOS:
        split = "training"
    elif name in TEST_SCENARIOS:
        split = "held-out"
    else:  # pragma: no cover - guarded by the ALL_SCENARIOS membership check above
        raise ValueError(f"Scenario without a split: {name}")

    sensor_rows = {
        "Sensor A": {"detect_prob": a.detect_prob, "block_prob": a.block_prob,
                     "blocked_prob": _blocked(a), "guards": (
                         "internal_server" if topology_id == "aae_v1" else "web_server, internal_server")},
        "Sensor B": {"detect_prob": b.detect_prob, "block_prob": b.block_prob,
                     "blocked_prob": _blocked(b), "guards": (
                         "server_b" if topology_id == "aae_v1" else "mail_server, file_server")},
    }
    if topology_id in TOPOLOGY_V3_FAMILY:
        sensor_rows["Sensor C"] = {
            "detect_prob": None, "block_prob": None, "blocked_prob": None,
            "guards": "database", "configurable": True,
        }

    return {
        "name": name,
        "split": split,
        "description": scenario.description,
        "route_invariant": route_invariant,
        "route_sensitive": not route_invariant,
        "expected_route": expected,
        "sensors": sensor_rows,
        "detection_boost": scenario.detection_boost,
    }


def describe_profile(profile):
    """Short, factual sentences for a scenario profile."""
    parts = [f"{profile['split'].capitalize()} scenario."]
    if profile["route_invariant"]:
        parts.append("Both sensors are identical, so the route cannot change the outcome.")
    elif profile["expected_route"] is None:
        parts.append("The sensors differ, but their configured blocking probabilities are equal.")
    else:
        parts.append(
            f"The route matters: the lower configured blocking probability is on "
            f"{profile['expected_route']}."
        )
    if profile["detection_boost"]:
        parts.append(
            f"After a detection, the detection probability rises by {profile['detection_boost']}."
        )
    return " ".join(parts)
