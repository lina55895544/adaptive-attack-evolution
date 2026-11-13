"""Run repeated simulation attempts and record every event.

This module is the single place where an attempt is executed. Attack evolution
(``src.attack_evolution``) and the dashboard's live runs both call
``run_session``, so they cannot drift apart.

A session is a sequence of independent attempts. Each attempt starts a new
``SimulationEnvironment`` (new defense seed). A ``QLearningAgent`` keeps its
Q-table across attempts, and it is updated after every transition when
``learn=True``. Any other policy only has ``select_action(state, actions)``
and is never updated.

Recorded events
---------------
* ``attempt_start``: an attempt begins at the attacker node.
* ``decision``: one transition. Holds the state key, the Q-values before the
  decision, the chosen action, the defense outcome, the reward, the Q-value
  after the update and whether the transition terminated the attempt.
* ``attempt_end``: the terminal state of the attempt.

Events carry ``run_id`` and a session-wide ``event_index``. No wall-clock time
is recorded: ordering comes from ``event_index``.
"""

from dataclasses import dataclass, field

from src.adaptive_replanner import AdaptiveReplanner
from src.q_learning_agent import QLearningAgent
from src.network_model import TOPOLOGY_V1
from src.rewards import reward_components, transition_reward
from src.scenarios import get_scenario
from src.simulation_environment import SimulationEnvironment


DEFAULT_ALPHA = 0.1
DEFAULT_GAMMA = 0.95
ROUTE_NODE = "web_server"


@dataclass
class SessionResult:
    run_id: str
    scenario: str
    policy: str
    learning: bool
    seed: int
    max_steps: int
    events: list = field(default_factory=list)
    summaries: list = field(default_factory=list)
    agent: object = None

    @property
    def max_decisions(self):
        return self.max_steps


def _state_dict(key):
    scenario, node, defense_mode, progress_steps = key
    return {
        "scenario": scenario,
        "node": node,
        "defense_mode": defense_mode,
        "progress_steps": progress_steps,
    }


def _greedy(q_values):
    """Return (greedy_action, is_tie). greedy_action is None when tied."""
    if not q_values:
        return None, False
    best = max(q_values.values())
    best_actions = [action for action, value in q_values.items() if value == best]
    if len(best_actions) == 1:
        return best_actions[0], False
    return None, True


class SessionStream:
    """Run a session one recorded event at a time.

    ``next_event()`` advances the engine by exactly one event and returns it.
    ``run_all()`` consumes the rest and returns the ``SessionResult``. Both
    paths execute the same code, so a stepped run and a batch run record the
    same events.
    """

    def __init__(
        self,
        policy,
        scenario_name,
        attempts,
        seed,
        max_steps=10,
        learn=False,
        run_id="session",
        policy_name=None,
        topology_id=TOPOLOGY_V1,
        max_decisions=None,
        sensor_c_enabled=False,
        sensor_c_detect_prob=0.5,
        sensor_c_block_prob=0.2,
        adaptive_replanning=False,
        avoid_blocked_edges=True,
    ):
        if attempts < 1:
            raise ValueError("attempts must be at least 1")
        cap = max_decisions if max_decisions is not None else max_steps
        if cap < 1:
            raise ValueError("max_decisions must be at least 1")

        get_scenario(scenario_name)  # raises ValueError for unknown names

        self.is_agent = isinstance(policy, QLearningAgent)
        self.learning = bool(learn and self.is_agent)
        if adaptive_replanning and not self.is_agent:
            raise TypeError("adaptive_replanning requires a QLearningAgent")
        self.adaptive_replanning = bool(adaptive_replanning)
        self.avoid_blocked_edges = bool(avoid_blocked_edges)
        if policy_name is None:
            policy_name = type(policy).__name__
        self.policy = policy
        self.scenario_name = scenario_name
        self.attempts = attempts
        self.seed = seed
        self.max_steps = cap
        self.max_decisions = cap
        self.topology_id = topology_id
        from src.network_model import TOPOLOGY_V3_FAMILY
        self.sensor_c_enabled = bool(sensor_c_enabled and topology_id in TOPOLOGY_V3_FAMILY)
        self.sensor_c_detect_prob = sensor_c_detect_prob
        self.sensor_c_block_prob = sensor_c_block_prob
        self.run_id = run_id
        self.policy_name = policy_name
        self.result = SessionResult(
            run_id=run_id,
            scenario=scenario_name,
            policy=policy_name,
            learning=self.learning,
            seed=seed,
            max_steps=cap,
            agent=policy if self.is_agent else None,
        )
        self.done = False
        self._generator = self._run()

    def next_event(self):
        """Advance the engine by one event. Returns None when the run is finished."""
        if self.done:
            return None
        try:
            return next(self._generator)
        except StopIteration:
            self.done = True
            return None

    def run_all(self):
        while self.next_event() is not None:
            pass
        return self.result

    def _run(self):
        result = self.result
        is_agent = self.is_agent
        learning = self.learning
        policy = self.policy
        policy_name = self.policy_name
        scenario_name = self.scenario_name
        seed = self.seed
        attempts = self.attempts
        max_steps = self.max_steps
        topology_id = self.topology_id
        sensor_c_enabled = self.sensor_c_enabled
        sensor_c_detect_prob = self.sensor_c_detect_prob
        sensor_c_block_prob = self.sensor_c_block_prob
        run_id = self.run_id
        event_index = 0

        def add(event):
            nonlocal event_index
            phase_order = {
                "attempt_start": 0, "decision_made": 1,
                "action_selected": 1, "defense_responded": 2,
                "feedback_observed": 2, "q_updated": 3,
                "q_update_skipped": 3, "replan_triggered": 4,
                "route_replanned": 5, "route_completed": 6,
                "attempt_terminated": 7, "attempt_end": 8,
            }.get(event.get("event_type"), 0)
            event["event_index"] = event_index
            event["sequence_number"] = event_index
            event["event_id"] = f"{run_id}:{event_index}"
            event["schema_version"] = 2
            event["event_schema_version"] = 2
            event["simulation_tick"] = event_index
            event["phase_order"] = phase_order
            if self.adaptive_replanning:
                event.setdefault("model_variant", "aae_v3_r2_adaptive_replanning_v1")
            event["event_phase"] = {
                "attempt_start": "attempt_started",
                "decision": "decision_made",
                "attempt_end": "attempt_ended",
            }.get(event.get("event_type"), event.get("event_type"))
            event.setdefault("simulation_timestamp", event_index)
            event.setdefault("elapsed_simulation_time", event_index)
            event.setdefault("experiment_version", topology_id)
            event_index += 1
            result.events.append(event)
            return event

        last_outcome_by_state = {}
        previous_route_outcome = "NONE"

        for attempt in range(1, attempts + 1):
            env = SimulationEnvironment(
                max_decisions=max_steps,
                scenario_name=scenario_name,
                seed=seed + attempt,
                topology_id=topology_id,
                sensor_c_enabled=sensor_c_enabled,
                sensor_c_detect_prob=sensor_c_detect_prob,
                sensor_c_block_prob=sensor_c_block_prob,
            )
            state = env.reset()

            yield add({
                "event_type": "attempt_start",
                "run_id": run_id,
                "attempt": attempt,
                "attempt_id": f"{run_id}:attempt:{attempt}",
                "decision_id": None,
                "topology_id": topology_id,
                "scenario": scenario_name,
                "node": state.current_node,
                "state": {
                    "node": state.current_node, "defense_mode": state.defense_mode,
                    "progress_steps": state.progress_steps,
                    "decision_count": state.decision_count,
                },
                "decision_count": state.decision_count,
                "progress_steps": state.progress_steps,
                "env_seed": seed + attempt,
                "policy": policy_name,
                "sensor_c_enabled": sensor_c_enabled,
                "sensor_c_detect_prob": sensor_c_detect_prob if sensor_c_enabled else None,
                "sensor_c_block_prob": sensor_c_block_prob if sensor_c_enabled else None,
                "feedback_mode": getattr(policy, "feedback_mode", "full"),
            })

            route_choice = ""
            route_outcome = "NONE"
            prior_route_feedback = previous_route_outcome
            total_reward = 0.0
            step_number = 0
            actual_path = [state.current_node]
            planner = (AdaptiveReplanner(
                policy, env.graph, avoid_blocked_edges=self.avoid_blocked_edges,
            ) if self.adaptive_replanning else None)
            current_plan = None
            if planner is not None:
                planner.reset_attempt()
                current_plan = planner.plan(state)
                if current_plan is None:
                    env.terminate("no_viable_route")
                    yield add({
                        "event_type": "attempt_terminated",
                        "run_id": run_id, "attempt": attempt,
                        "attempt_id": f"{run_id}:attempt:{attempt}",
                        "terminal_reason": "no_viable_route",
                        "final_node": state.current_node,
                        "decision_count": state.decision_count,
                        "actual_path": list(actual_path),
                    })
                else:
                    yield add({
                        "event_type": "route_replanned",
                        "run_id": run_id, "attempt": attempt,
                        "attempt_id": f"{run_id}:attempt:{attempt}",
                        "scenario": scenario_name, "from_node": state.current_node,
                        "target_node": planner.target,
                        "selected_route": list(current_plan.route),
                        "q_best_route": list(current_plan.q_best_route),
                        "selected_route_score": current_plan.score,
                        "q_best_route_score": current_plan.q_best_score,
                        "candidate_routes": current_plan.candidates,
                        "blocked_edges_avoided": [list(edge) for edge in current_plan.avoided_edges],
                        "retry_fallback": current_plan.retry_fallback,
                        "planning_tie_break": current_plan.planning_tie_break,
                        "replan_trigger": "attempt_start",
                        "route_change_cause": "initial_plan",
                        "route_changed": True,
                    })

            while state.episode_status == "active":
                actions = env.available_actions()
                if not actions:
                    if planner is not None and state.current_node != planner.target:
                        env.terminate("no_viable_route")
                    break

                from_node = state.current_node
                if is_agent:
                    state_key = policy.state_key(state)
                    q_before = policy.get_q_values(state_key, actions)
                    if planner is not None:
                        if current_plan is None or current_plan.route[0] != from_node:
                            current_plan = planner.plan(state)
                        if current_plan is None or len(current_plan.route) < 2:
                            env.terminate("no_viable_route")
                            break
                        action = current_plan.route[1]
                        policy.last_selection = {
                            "reason": (
                                "adaptive_route_tie_break" if current_plan.planning_tie_break
                                else "temporary_block_avoidance" if current_plan.avoidance_active
                                else "adaptive_q_route_score"
                            ),
                            "action": action,
                            "tie": current_plan.planning_tie_break,
                            "planned_route": list(current_plan.route),
                        }
                    else:
                        action = policy.select_action(state_key, actions, training=False)
                    greedy_action, is_tie = _greedy(q_before)
                else:
                    state_key = None
                    q_before = {}
                    action = policy.select_action(state, actions)
                    greedy_action, is_tie = None, False

                prior_feedback = (
                    last_outcome_by_state.get(state_key, "NONE") if is_agent else "NONE"
                )
                previous_outcome = state.previous_outcome
                steps_before = state.steps
                progress_before = state.progress_steps
                defense_mode_before = state.defense_mode
                step_number += 1
                decision_id = f"{run_id}:attempt:{attempt}:decision:{step_number}"
                planned_route_before = list(current_plan.route) if current_plan is not None else []
                if planner is not None:
                    yield add({
                        "event_type": "action_selected",
                        "run_id": run_id, "attempt": attempt,
                        "attempt_id": f"{run_id}:attempt:{attempt}",
                        "decision_id": decision_id, "scenario": scenario_name,
                        "from_node": from_node, "to_node": action,
                        "intended_target": planner.target,
                        "planned_route": planned_route_before,
                        "selection_reason": policy.last_selection.get("reason"),
                        "is_exploration": False,
                        "q_values": q_before,
                    })
                sensor_id = env.graph.nodes[action].get("sensor")
                effective_detection_probability = (
                    env.defense.effective_detect_prob(sensor_id) if sensor_id else 0.0
                )
                effective_blocking_probability = (
                    env.defense.effective_block_prob(sensor_id) if sensor_id else 0.0
                )
                yield add({
                    "event_type": "decision_made",
                    "run_id": run_id,
                    "attempt": attempt,
                    "attempt_id": f"{run_id}:attempt:{attempt}",
                    "decision_id": decision_id,
                    "topology_id": topology_id,
                    "step": step_number,
                    "scenario": scenario_name,
                    "from_node": from_node,
                    "to_node": action,
                    "available_actions": list(actions),
                    "state": _state_dict(state_key) if is_agent else {
                        "scenario": scenario_name,
                        "node": from_node,
                        "defense_mode": defense_mode_before,
                        "progress_steps": progress_before,
                    },
                    "q_state": _state_dict(state_key) if is_agent else None,
                    "simulation_state": {
                        "scenario": scenario_name,
                        "node": from_node,
                        "defense_mode": defense_mode_before,
                        "progress_steps": progress_before,
                        "decision_count": state.decision_count,
                    },
                    "prior_feedback": prior_feedback,
                    "q_values_before": q_before,
                    "selected_q_before": q_before.get(action) if is_agent else None,
                    "epsilon": policy.epsilon if is_agent else None,
                    "greedy_action": greedy_action,
                    "is_tie": is_tie,
                    "selection_reason": (
                        policy.last_selection.get("reason", "unknown")
                        if is_agent else f"policy:{policy_name}"
                    ),
                    "is_exploration": bool(
                        is_agent and policy.last_selection.get("reason") == "epsilon_exploration"
                    ),
                    **({
                        "planned_route_before_feedback": planned_route_before,
                        "intended_target": planner.target,
                        "planner_selection_reason": policy.last_selection.get("reason"),
                    } if planner is not None else {}),
                })

                state, result_step = env.step(action)
                transition = env.event_log[-1]
                reward = transition_reward(
                    result_step.outcome,
                    result_step.transition_allowed,
                    transition["to_node"],
                    feedback_mode=getattr(policy, "feedback_mode", "full"),
                )
                reward_parts = reward_components(
                    result_step.outcome, result_step.transition_allowed, transition["to_node"],
                    feedback_mode=getattr(policy, "feedback_mode", "full"),
                )
                total_reward += reward
                if from_node == ROUTE_NODE:
                    route_choice = action
                    route_outcome = result_step.outcome.value
                if result_step.transition_allowed:
                    actual_path.append(action)

                yield add({
                    "event_type": "defense_responded", "run_id": run_id,
                    "attempt": attempt, "attempt_id": f"{run_id}:attempt:{attempt}",
                    "decision_id": decision_id, "scenario": scenario_name,
                    "from_node": from_node, "requested_node": action,
                    "sensor_id": result_step.sensor_id,
                    "effective_detection_probability": effective_detection_probability,
                    "effective_blocking_probability": effective_blocking_probability,
                    "sensor_enabled": bool(sensor_id and sensor_id not in env.defense.disabled_sensors),
                    "outcome": result_step.outcome.value,
                    "detected": result_step.detected,
                    "transition_allowed": result_step.transition_allowed,
                    "current_node_after": state.current_node,
                    "entered_node": action if result_step.transition_allowed else None,
                    "attempted_node": action,
                    "reward": reward,
                    "reward_components": reward_parts,
                    "decision_count": state.decision_count,
                    "progress_steps": state.progress_steps,
                    "state_after": {
                        "scenario": scenario_name, "node": state.current_node,
                        "defense_mode": state.defense_mode,
                        "progress_steps": state.progress_steps,
                    },
                    "defense_mode_after": state.defense_mode,
                    "defense_mode_before": defense_mode_before,
                    "progress_steps_after": state.progress_steps,
                    "episode_status": state.episode_status,
                    "terminated": state.episode_status != "active",
                    "terminal_reason": state.terminal_reason,
                    **({
                        "planned_route_before_feedback": planned_route_before,
                        "intended_target": planner.target,
                    } if planner is not None else {}),
                })
                if planner is not None:
                    yield add({
                        "event_type": "feedback_observed",
                        "run_id": run_id, "attempt": attempt,
                        "attempt_id": f"{run_id}:attempt:{attempt}",
                        "decision_id": decision_id, "scenario": scenario_name,
                        "from_node": from_node, "attempted_node": action,
                        "outcome": result_step.outcome.value,
                        "detected": result_step.detected,
                        "transition_allowed": result_step.transition_allowed,
                        "current_node_after": state.current_node,
                        "observed_feedback": result_step.outcome.value,
                        "feedback_source": "defense_response",
                        "reward": reward,
                    })
                q_after = q_before.get(action) if is_agent else None
                q_values_after = dict(q_before) if is_agent else {}
                future_q = None
                target = None
                alpha = policy.alpha if is_agent else None
                gamma = policy.gamma if is_agent else None
                if is_agent:
                    new_key = policy.state_key(state)
                    # The safety cap truncates collection, not the MDP state.
                    true_terminal = state.terminal_reason in ("reached_database", "dead_end")
                    next_actions = [] if true_terminal else list(env.graph.successors(state.current_node))
                    future_q = (max(policy.q_table.get((new_key, a), 0.0)
                                    for a in next_actions) if next_actions else 0.0)
                    target = reward + policy.gamma * future_q
                    if learning:
                        policy.update(state_key, action, reward, new_key, next_actions, true_terminal)
                        q_after = policy.get_q_values(state_key, actions)[action]
                        q_values_after = policy.get_q_values(state_key, actions)
                    last_outcome_by_state[state_key] = result_step.outcome.value

                yield add({
                    "event_type": "q_updated" if learning else "q_update_skipped",
                    "run_id": run_id, "attempt": attempt,
                    "attempt_id": f"{run_id}:attempt:{attempt}",
                    "decision_id": decision_id, "scenario": scenario_name,
                    "state": _state_dict(state_key) if is_agent else {
                        "scenario": scenario_name, "node": from_node,
                        "defense_mode": defense_mode_before,
                        "progress_steps": progress_before,
                    },
                    "action": action,
                    "state_after": {
                        "scenario": scenario_name, "node": state.current_node,
                        "defense_mode": state.defense_mode,
                        "progress_steps": state.progress_steps,
                    },
                    "q_state_after": _state_dict(new_key) if is_agent else None,
                    "q_before": q_before.get(action) if is_agent else None,
                    "selected_q_before": q_before.get(action) if is_agent else None,
                    "q_after": q_after, "reward": reward, "alpha": alpha,
                    "gamma": gamma, "future_q": future_q, "target": target,
                    "td_error": (target - q_before.get(action)) if is_agent and target is not None else None,
                    "future_actions": list(next_actions) if is_agent else [],
                    "terminal_update": bool(is_agent and true_terminal),
                    "learning_update": learning,
                    "skip_reason": None if learning else (
                        "frozen_or_baseline_policy" if not is_agent else "learning_disabled"
                    ),
                    **({
                        "planned_route_before_feedback": planned_route_before,
                        "q_values_before": q_before,
                        "q_values_after": q_values_after,
                        "q_value_after": q_after,
                        "intended_target": planner.target,
                    } if planner is not None else {}),
                })

                if planner is not None:
                    if state.current_node == planner.target:
                        yield add({
                            "event_type": "route_completed",
                            "run_id": run_id, "attempt": attempt,
                            "attempt_id": f"{run_id}:attempt:{attempt}",
                            "decision_id": decision_id, "scenario": scenario_name,
                            "target_node": planner.target,
                            "actual_path": list(actual_path),
                            "reached_database": True,
                        })
                    elif state.episode_status == "active":
                        if result_step.outcome.value == "BLOCKED" and self.avoid_blocked_edges:
                            planner.observe_block(from_node, action)
                        yield add({
                            "event_type": "replan_triggered",
                            "run_id": run_id, "attempt": attempt,
                            "attempt_id": f"{run_id}:attempt:{attempt}",
                            "decision_id": decision_id, "scenario": scenario_name,
                            "trigger": "defense_feedback",
                            "outcome": result_step.outcome.value,
                            "from_node": from_node, "attempted_node": action,
                            "current_node": state.current_node,
                            "q_updated": bool(learning),
                            "q_value_before": q_before.get(action),
                            "q_value_after": q_after,
                        })
                        next_plan = planner.plan(state)
                        if next_plan is None:
                            env.terminate("no_viable_route")
                            yield add({
                                "event_type": "attempt_terminated",
                                "run_id": run_id, "attempt": attempt,
                                "attempt_id": f"{run_id}:attempt:{attempt}",
                                "decision_id": decision_id,
                                "terminal_reason": "no_viable_route",
                                "final_node": state.current_node,
                                "decision_count": state.decision_count,
                                "actual_path": list(actual_path),
                            })
                            current_plan = None
                        else:
                            expected = (
                                tuple(planned_route_before)
                                if result_step.outcome.value == "BLOCKED"
                                else tuple(planned_route_before[1:])
                            )
                            route_changed = expected != next_plan.route
                            q_preference_changed = (
                                tuple(current_plan.q_best_route) != next_plan.q_best_route
                            ) if current_plan is not None else False
                            prior_edges = set(zip(expected, expected[1:]))
                            selected_edges = set(zip(next_plan.route, next_plan.route[1:]))
                            avoidance_changed = bool(
                                next_plan.avoidance_active
                                and prior_edges.intersection(next_plan.avoided_edges)
                                and not selected_edges.intersection(next_plan.avoided_edges)
                            )
                            causes = []
                            if route_changed and q_preference_changed:
                                causes.append("q_learning")
                            if route_changed and avoidance_changed:
                                causes.append("temporary_block_avoidance")
                            if not causes:
                                causes.append("receding_horizon_q_score" if route_changed else "unchanged_continuation")
                            yield add({
                                "event_type": "route_replanned",
                                "run_id": run_id, "attempt": attempt,
                                "attempt_id": f"{run_id}:attempt:{attempt}",
                                "decision_id": decision_id, "scenario": scenario_name,
                                "from_node": state.current_node,
                                "target_node": planner.target,
                                "previous_route": planned_route_before,
                                "expected_continuation": list(expected),
                                "selected_route": list(next_plan.route),
                                "q_best_route_before": list(current_plan.q_best_route) if current_plan else [],
                                "q_best_route": list(next_plan.q_best_route),
                                "selected_route_score": next_plan.score,
                                "q_best_route_score": next_plan.q_best_score,
                                "candidate_routes": next_plan.candidates,
                                "blocked_edges_avoided": [list(edge) for edge in next_plan.avoided_edges],
                                "retry_fallback": next_plan.retry_fallback,
                                "planning_tie_break": next_plan.planning_tie_break,
                                "q_preference_changed": q_preference_changed,
                                "route_changed": route_changed,
                                "route_change_cause": "both" if len(causes) > 1 else causes[0],
                                "replan_trigger": "defense_feedback",
                            })
                            current_plan = next_plan

            previous_route_outcome = route_outcome
            terminal_reason = state.terminal_reason
            reached = state.current_node == "database"

            if planner is not None:
                yield add({
                    "event_type": "attempt_terminated",
                    "run_id": run_id, "attempt": attempt,
                    "attempt_id": f"{run_id}:attempt:{attempt}",
                    "scenario": scenario_name,
                    "terminal_reason": terminal_reason or "no_legal_actions",
                    "final_node": state.current_node,
                    "decision_count": state.decision_count,
                    "reached_database": reached,
                    "actual_path": list(actual_path),
                })

            yield add({
                "event_type": "attempt_end",
                "run_id": run_id,
                "attempt": attempt,
                "attempt_id": f"{run_id}:attempt:{attempt}",
                "scenario": scenario_name,
                "final_node": state.current_node,
                "terminal_reason": terminal_reason,
                "steps": state.steps,
                "decision_count": state.decision_count,
                "progress_steps": state.progress_steps,
                "blocked_transitions": sum(e["outcome"] == "BLOCKED" for e in env.event_log),
                "topology_id": topology_id,
                "total_reward": total_reward,
                "reached_database": reached,
                "route_choice": route_choice,
                "route_outcome": route_outcome,
            })

            result.summaries.append({
                "attempt": attempt,
                "attempt_id": f"{run_id}:attempt:{attempt}",
                "scenario": scenario_name,
                "route_choice": route_choice,
                "route_outcome": route_outcome,
                "final_node": state.current_node,
                "terminal_reason": terminal_reason,
                "steps": state.steps,
                "decision_count": state.decision_count,
                "progress_steps": state.progress_steps,
                "blocked_transitions": sum(e["outcome"] == "BLOCKED" for e in env.event_log),
                "topology_id": topology_id,
                "total_reward": total_reward,
                "reached_database": reached,
                "prior_route_feedback": prior_route_feedback,
            })

        return result


def run_session(
    policy,
    scenario_name,
    attempts,
    seed,
    max_steps=10,
    learn=False,
    run_id="session",
    policy_name=None,
    topology_id=TOPOLOGY_V1,
    max_decisions=None,
    sensor_c_enabled=False,
    sensor_c_detect_prob=0.5,
    sensor_c_block_prob=0.2,
    adaptive_replanning=False,
    avoid_blocked_edges=True,
):
    """Run ``attempts`` independent attempts and return a ``SessionResult``.

    ``learn`` is honoured only for a ``QLearningAgent``. The agent is updated
    in place, so pass a copy if the caller must keep the original table.
    """
    return SessionStream(
        policy,
        scenario_name,
        attempts,
        seed,
        max_steps=max_steps,
        learn=learn,
        run_id=run_id,
        policy_name=policy_name,
        topology_id=topology_id,
        max_decisions=max_decisions,
        sensor_c_enabled=sensor_c_enabled,
        sensor_c_detect_prob=sensor_c_detect_prob,
        sensor_c_block_prob=sensor_c_block_prob,
        adaptive_replanning=adaptive_replanning,
        avoid_blocked_edges=avoid_blocked_edges,
    ).run_all()
