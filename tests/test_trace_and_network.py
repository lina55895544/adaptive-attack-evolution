"""Step traces come from the real engine; the topology view reflects them."""

import src.trace as trace_module
from src.defense_model import DefenseOutcome, evaluate_event
from src.q_learning_agent import QLearningAgent
from src.simulation_environment import SimulationEnvironment
from src.trace import run_traced_episode
from webui.network_map import render_map


class GoToServerB:
    """Policy that prefers server_b whenever it is available."""

    def select_action(self, state, actions):
        return "server_b" if "server_b" in actions else actions[0]


class AlwaysFirst:
    def select_action(self, state, actions):
        return actions[0]


def test_trace_steps_match_direct_engine_run():
    trace = run_traced_episode(GoToServerB(), "a_strong_b_weak", seed=11)

    env = SimulationEnvironment(max_steps=10, scenario_name="a_strong_b_weak", seed=11)
    env.reset()
    policy = GoToServerB()
    expected = []
    while env.state.episode_status == "active":
        actions = env.available_actions()
        if not actions:
            break
        env.step(policy.select_action(env.state, actions))
        expected.append(env.event_log[-1]["to_node"])

    assert [s["to_node"] for s in trace["steps"]] == expected
    assert trace["status"] == "terminated"
    assert trace["final_node"] == env.state.current_node
    assert trace["terminal_reason"] == env.state.terminal_reason


def test_trace_is_reproducible_and_does_not_update_agent():
    agent = QLearningAgent(seed=3, epsilon=0.0, epsilon_min=0.0)
    before = dict(agent.q_table)

    first = run_traced_episode(agent, "balanced", seed=5)
    second = run_traced_episode(agent, "balanced", seed=5)

    assert first == second
    assert agent.q_table == before


def test_trace_retries_blocked_transition_until_safety_cap(monkeypatch):
    class BlockingEnvironment(SimulationEnvironment):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.defense.decide = lambda sensor_id=None: evaluate_event(
                DefenseOutcome.BLOCKED if sensor_id else DefenseOutcome.NOT_DETECTED,
                sensor_id,
            )

    monkeypatch.setattr(trace_module, "SimulationEnvironment", BlockingEnvironment)

    trace = run_traced_episode(AlwaysFirst(), "balanced", seed=1)

    assert trace["terminal_reason"] == "max_decisions"
    assert all(not step["transition_allowed"] for step in trace["steps"][2:])
    assert trace["final_node"] == "web_server"
    assert len(trace["steps"]) == 10
    assert all(step["current_node_after"] == "web_server" for step in trace["steps"][2:])


def test_trace_rejects_invalid_max_steps():
    try:
        run_traced_episode(AlwaysFirst(), "balanced", seed=1, max_steps=0)
    except ValueError:
        return
    raise AssertionError("max_steps=0 should be rejected")


def test_map_includes_every_node_of_the_model():
    from src.network_model import build_network

    html = render_map(
        route=["attacker", "internet", "web_server", "server_b"],
        blocked_at="database",
        scenario="a_strong_b_weak",
    )

    for node in build_network().nodes:
        assert f'data-node="{node}"' in html
    assert html.startswith('<div class="aae-map">')
    assert "<svg" in html
