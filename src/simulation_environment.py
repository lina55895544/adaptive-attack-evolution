
from dataclasses import dataclass

from src.network_model import build_network
from src.scenarios import build_defense


@dataclass
class SimulationState:
    current_node: str
    previous_outcome: str
    episode_status: str
    steps: int
    scenario_name: str = "balanced"
    terminal_reason: str = ""


class SimulationEnvironment:
    def __init__(self, max_steps=10, 
        scenario_name="balanced", seed=None):
        if max_steps < 1:
            raise ValueError("max_steps must be at least 1")

        self.graph = build_network()
        self.defense = build_defense(scenario_name, seed=seed)
        self.scenario_name = scenario_name
        self.max_steps = max_steps
        self.state = None
        self.event_log = []

    def reset(self):
        self.event_log = []
        self.defense.reset()
        self.state = SimulationState(
            current_node="attacker",
            previous_outcome="NONE",
            episode_status="active",
            steps=0,
            scenario_name=self.scenario_name,
            terminal_reason="",
        )
        return self.state

    def available_actions(self):
        if self.state is None:
            raise RuntimeError("Call reset() before requesting actions")

        if self.state.episode_status != "active":
            return []

        return list(self.graph.successors(self.state.current_node))

    def step(self, next_node):
        if self.state is None:
            raise RuntimeError("Call reset() before stepping")

        if self.state.episode_status != "active":
            raise RuntimeError("The episode has already terminated")

        if next_node not in self.available_actions():
            raise ValueError("Transition is not allowed by the graph")


        sensor_id = self.graph.nodes[next_node].get("sensor")
        result = self.defense.decide(sensor_id)
        self.state.steps += 1

        self.event_log.append({
            "from_node": self.state.current_node,
            "to_node": next_node,
            "outcome": result.outcome.value,
            "detected": result.detected,
            "transition_allowed": result.transition_allowed,
            "sensor_id": result.sensor_id,
        })

        if result.transition_allowed:
            self.state.current_node = next_node

        self.state.previous_outcome = result.outcome.value

        # A BLOCKED transition leaves current_node unchanged, so the
        # destination never enters the state. The attempt ends there.
        if not result.transition_allowed:
            self._terminate("blocked")
        elif next_node == "database":
            self._terminate("reached_database")
        elif not self.graph.successors(self.state.current_node):
            self._terminate("dead_end")
        elif self.state.steps >= self.max_steps:
            self._terminate("max_steps")

        return self.state, result

    def _terminate(self, reason):
        self.state.episode_status = "terminated"
        self.state.terminal_reason = reason
