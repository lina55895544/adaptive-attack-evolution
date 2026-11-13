from dataclasses import dataclass

from src.network_model import TOPOLOGY_V1, TOPOLOGY_V3_FAMILY, build_network
from src.scenarios import build_defense


@dataclass
class SimulationState:
    current_node: str
    previous_outcome: str
    episode_status: str
    steps: int = 0  # compatibility alias for progress_steps
    scenario_name: str = "balanced"
    terminal_reason: str = ""
    defense_mode: bool = False
    decision_count: int = 0
    progress_steps: int = 0
    topology_id: str = TOPOLOGY_V1


class SimulationEnvironment:
    """Directed-network simulator. Blocks reject an edge without ending an attempt."""

    def __init__(self, max_steps=10, scenario_name="balanced", seed=None,
                 topology_id=TOPOLOGY_V1, max_decisions=None,
                 sensor_c_enabled=False, sensor_c_detect_prob=0.5,
                 sensor_c_block_prob=0.2):
        cap = max_decisions if max_decisions is not None else max_steps
        if cap < 1:
            raise ValueError("max_decisions must be at least 1")
        self.graph = build_network(topology_id)
        self.topology_id = topology_id
        self.sensor_c_enabled = bool(sensor_c_enabled and topology_id in TOPOLOGY_V3_FAMILY)
        self.sensor_c_detect_prob = sensor_c_detect_prob
        self.sensor_c_block_prob = sensor_c_block_prob
        self.defense = build_defense(
            scenario_name, seed=seed, topology_id=topology_id,
            sensor_c_enabled=self.sensor_c_enabled,
            sensor_c_detect_prob=sensor_c_detect_prob,
            sensor_c_block_prob=sensor_c_block_prob,
        )
        self.scenario_name = scenario_name
        self.max_decisions = cap
        self.max_steps = cap  # legacy API
        self.state = None
        self.event_log = []

    def reset(self):
        self.event_log = []
        self.defense.reset()
        self.state = SimulationState(
            current_node="attacker", previous_outcome="NONE",
            episode_status="active", steps=0, scenario_name=self.scenario_name,
            terminal_reason="", defense_mode=False, decision_count=0,
            progress_steps=0, topology_id=self.topology_id,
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

        from_node = self.state.current_node
        state_before = {
            "current_node": from_node,
            "defense_mode": self.state.defense_mode,
            "progress_steps": self.state.progress_steps,
        }
        sensor_id = self.graph.nodes[next_node].get("sensor")
        result = self.defense.decide(sensor_id)
        self.state.decision_count += 1
        self.state.steps = self.state.decision_count
        if result.transition_allowed:
            self.state.current_node = next_node
            self.state.progress_steps += 1
        self.state.previous_outcome = result.outcome.value
        self.state.defense_mode = self.state.defense_mode or bool(result.detected)

        if result.transition_allowed and next_node == "database":
            self._terminate("reached_database")
        elif result.transition_allowed and not self.graph.successors(self.state.current_node):
            self._terminate("dead_end")
        elif self.state.decision_count >= self.max_decisions:
            self._terminate("max_decisions")

        self.event_log.append({
            "from_node": from_node, "to_node": next_node,
            "outcome": result.outcome.value, "detected": result.detected,
            "transition_allowed": result.transition_allowed,
            "sensor_id": result.sensor_id, "state_before": state_before,
            "state_after": {
                "current_node": self.state.current_node,
                "defense_mode": self.state.defense_mode,
                "progress_steps": self.state.progress_steps,
            },
            "decision_count": self.state.decision_count,
            "progress_steps": self.state.progress_steps,
            "episode_status": self.state.episode_status,
            "terminal_reason": self.state.terminal_reason,
        })
        return self.state, result

    def _terminate(self, reason):
        self.state.episode_status = "terminated"
        self.state.terminal_reason = reason

    def terminate(self, reason):
        """Safely terminate an active attempt for a simulator-level reason."""
        if self.state is None:
            raise RuntimeError("Call reset() before terminating")
        if self.state.episode_status == "active":
            self._terminate(reason)
        return self.state
