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

from src.q_learning_agent import QLearningAgent
from src.rewards import transition_reward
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


def _state_dict(key):
    scenario, node, previous_outcome, steps = key
    return {
        "scenario": scenario,
        "node": node,
        "previous_outcome": previous_outcome,
        "steps": steps,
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
    ):
        if attempts < 1:
            raise ValueError("attempts must be at least 1")
        if max_steps < 1:
            raise ValueError("max_steps must be at least 1")

        get_scenario(scenario_name)  # raises ValueError for unknown names

        self.is_agent = isinstance(policy, QLearningAgent)
        self.learning = bool(learn and self.is_agent)
        if policy_name is None:
            policy_name = type(policy).__name__
        self.policy = policy
        self.scenario_name = scenario_name
        self.attempts = attempts
        self.seed = seed
        self.max_steps = max_steps
        self.run_id = run_id
        self.policy_name = policy_name
        self.result = SessionResult(
            run_id=run_id,
            scenario=scenario_name,
            policy=policy_name,
            learning=self.learning,
            seed=seed,
            max_steps=max_steps,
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
        run_id = self.run_id
        event_index = 0

        def add(event):
            nonlocal event_index
            event["event_index"] = event_index
            event_index += 1
            result.events.append(event)
            return event

        last_outcome_by_state = {}
        previous_route_outcome = "NONE"

        for attempt in range(1, attempts + 1):
            env = SimulationEnvironment(
                max_steps=max_steps,
                scenario_name=scenario_name,
                seed=seed + attempt,
            )
            state = env.reset()

            yield add({
                "event_type": "attempt_start",
                "run_id": run_id,
                "attempt": attempt,
                "scenario": scenario_name,
                "node": state.current_node,
                "env_seed": seed + attempt,
                "policy": policy_name,
            })

            route_choice = ""
            route_outcome = "NONE"
            prior_route_feedback = previous_route_outcome
            total_reward = 0.0
            step_number = 0

            while state.episode_status == "active":
                actions = env.available_actions()
                if not actions:
                    break

                from_node = state.current_node
                if is_agent:
                    state_key = policy.state_key(state)
                    q_before = policy.get_q_values(state_key, actions)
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

                state, result_step = env.step(action)
                event = env.event_log[-1]
                reward = transition_reward(
                    result_step.outcome,
                    result_step.transition_allowed,
                    event["to_node"],
                )
                total_reward += reward
                step_number += 1

                q_after = q_before.get(action) if is_agent else None
                future_q = None
                target = None
                if is_agent:
                    new_key = policy.state_key(state)
                    done = state.episode_status != "active"
                    next_actions = [] if done else env.available_actions()
                    # The same quantity QLearningAgent.update uses, recorded so
                    # that the update can be checked from the event alone.
                    if done or not next_actions:
                        future_q = 0.0
                    else:
                        future_q = max(
                            policy.q_table.get((new_key, a), 0.0)
                            for a in next_actions
                        )
                    target = reward + policy.gamma * future_q
                    if learning:
                        policy.update(
                            state_key, action, reward, new_key, next_actions, done,
                        )
                        q_after = policy.get_q_values(state_key, actions)[action]
                    last_outcome_by_state[state_key] = result_step.outcome.value

                if from_node == ROUTE_NODE:
                    route_choice = action
                    route_outcome = result_step.outcome.value

                yield add({
                    "event_type": "decision",
                    "run_id": run_id,
                    "attempt": attempt,
                    "step": step_number,
                    "scenario": scenario_name,
                    "from_node": from_node,
                    "to_node": action,
                    "available_actions": list(actions),
                    "state": _state_dict(state_key) if is_agent else {
                        "scenario": scenario_name,
                        "node": from_node,
                        "previous_outcome": previous_outcome,
                        "steps": steps_before,
                    },
                    "prior_feedback": prior_feedback,
                    "q_values_before": q_before,
                    "selected_q_before": q_before.get(action) if is_agent else None,
                    "greedy_action": greedy_action,
                    "is_tie": is_tie,
                    "outcome": result_step.outcome.value,
                    "detected": result_step.detected,
                    "transition_allowed": result_step.transition_allowed,
                    "sensor_id": result_step.sensor_id,
                    "reward": reward,
                    "q_after": q_after,
                    "learning_update": learning,
                    "alpha": policy.alpha if is_agent else None,
                    "gamma": policy.gamma if is_agent else None,
                    "future_q": future_q,
                    "target": target,
                    "episode_status": state.episode_status,
                    "terminated": state.episode_status != "active",
                    "terminal_reason": state.terminal_reason,
                    "current_node_after": state.current_node,
                })

            previous_route_outcome = route_outcome
            terminal_reason = state.terminal_reason
            reached = state.current_node == "database"

            yield add({
                "event_type": "attempt_end",
                "run_id": run_id,
                "attempt": attempt,
                "scenario": scenario_name,
                "final_node": state.current_node,
                "terminal_reason": terminal_reason,
                "steps": state.steps,
                "total_reward": total_reward,
                "reached_database": reached,
                "route_choice": route_choice,
                "route_outcome": route_outcome,
            })

            result.summaries.append({
                "attempt": attempt,
                "scenario": scenario_name,
                "route_choice": route_choice,
                "route_outcome": route_outcome,
                "final_node": state.current_node,
                "terminal_reason": terminal_reason,
                "steps": state.steps,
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
    ).run_all()
