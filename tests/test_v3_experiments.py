import tempfile
import unittest
from pathlib import Path

from src.defense_model import DefenseOutcome
from src.defense_model import SensorProfile
from src.network_model import TOPOLOGY_V3
from src.provenance import validate_q_metadata, write_q_metadata
from src.q_learning_agent import QLearningAgent
from src.rewards import transition_reward
from src.simulation_environment import SimulationEnvironment
from src.network_model import build_network
from webui.network_map import render_map, render_node_details


class TestV3Conditions(unittest.TestCase):
    def test_sensor_c_disabled_is_inert_and_enabled_parameters_apply(self):
        disabled = SimulationEnvironment(
            scenario_name="balanced", seed=4, topology_id=TOPOLOGY_V3,
            sensor_c_enabled=False,
        )
        disabled.reset()
        disabled.defense.sensors["Sensor A"] = SensorProfile(0.0, 0.0)
        disabled.defense.sensors["Sensor B"] = SensorProfile(0.0, 0.0)
        for node in ("internet", "web_server", "authentication_server",
                     "application_server"):
            disabled.step(node)
        _, outcome = disabled.step("database")
        self.assertEqual(outcome.outcome, DefenseOutcome.NOT_DETECTED)
        self.assertFalse(outcome.detected)

        enabled = SimulationEnvironment(
            scenario_name="balanced", seed=4, topology_id=TOPOLOGY_V3,
            sensor_c_enabled=True, sensor_c_detect_prob=1.0,
            sensor_c_block_prob=1.0,
        )
        enabled.reset()
        enabled.defense.sensors["Sensor A"] = SensorProfile(0.0, 0.0)
        enabled.defense.sensors["Sensor B"] = SensorProfile(0.0, 0.0)
        for node in ("internet", "web_server", "authentication_server",
                     "application_server"):
            enabled.step(node)
        state, outcome = enabled.step("database")
        self.assertEqual(outcome.outcome, DefenseOutcome.BLOCKED)
        self.assertEqual(state.current_node, "application_server")

    def test_feedback_ablation_masks_defense_state_and_reward(self):
        regular = QLearningAgent(seed=1)
        ablated = QLearningAgent(seed=1, feedback_mode="feedback_ablation")
        before = ("balanced", "web_server", False, 2)
        after_detection = ("balanced", "web_server", True, 2)
        self.assertNotEqual(regular.state_key(before), regular.state_key(after_detection))
        self.assertEqual(ablated.state_key(before), ablated.state_key(after_detection))
        self.assertEqual(
            transition_reward(DefenseOutcome.BLOCKED, False, "web_server",
                              feedback_mode="feedback_ablation"),
            0.0,
        )

    def test_block_update_can_change_next_choice_without_forced_switch(self):
        agent = QLearningAgent(alpha=0.5, gamma=0.0, epsilon=0.0,
                               epsilon_min=0.0, collapse_defense_state=True)
        state = ("balanced", "internet", False, 1)
        after_block = ("balanced", "internet", True, 1)
        actions = ["web_server", "mail_server"]
        key = agent.state_key(state)
        agent.q_table[(key, "web_server")] = 0.0
        agent.q_table[(key, "mail_server")] = -0.1
        self.assertEqual(agent.select_action(state, actions, training=False), "web_server")
        agent.update(state, "web_server", -5.0, after_block, actions, done=False)
        self.assertEqual(agent.select_action(after_block, actions, training=False), "mail_server")

    def test_q_metadata_rejects_topology_and_sensor_mismatch(self):
        with tempfile.TemporaryDirectory() as folder:
            table = Path(folder) / "q_table.json"
            table.write_text("[]", encoding="utf-8")
            write_q_metadata(table, topology_id=TOPOLOGY_V3,
                             sensor_c_enabled=False, feedback_mode="full")
            validate_q_metadata(table, topology_id=TOPOLOGY_V3,
                                sensor_c_enabled=False, feedback_mode="full")
            with self.assertRaises(ValueError):
                validate_q_metadata(table, topology_id="aae_v2",
                                    sensor_c_enabled=False, feedback_mode="full")

    def test_v3_map_renders_every_model_edge_and_marks_blocked_target_unentered(self):
        graph = build_network(TOPOLOGY_V3)
        svg = render_map(topology_id=TOPOLOGY_V3,
                         route=["attacker", "internet"],
                         blocked_at="web_server", current="internet",
                         sensor_c_enabled=False)
        self.assertEqual(svg.count('class="edge inactive"'), 13)
        self.assertIn('class="edge blocked"', svg)
        for source, target in graph.edges:
            self.assertIn(f'data-from="{source}" data-to="{target}"', svg)
        self.assertIn('data-sensor="Sensor C"', svg)
        self.assertIn("disabled", svg)
        self.assertIn('data-node="web_server"', svg)
        self.assertIn("blocked_target", svg)
        details = render_node_details("database", topology_id=TOPOLOGY_V3,
                                      sensor_c_enabled=False)
        self.assertIn("installed on the database but disabled", details)


if __name__ == "__main__":
    unittest.main()
