
import random
import json
from pathlib import Path


# Placeholder used in place of the scenario name when the agent is
# scenario-agnostic. All scenarios then share one set of Q-values.
ANY_SCENARIO = "*"


class QLearningAgent:
    """Tabular Q-learning agent.

    Current state keys are 4-tuples ``(scenario, node, defense_mode, progress_steps)``.
    ``scenario`` is the real scenario name when ``scenario_aware`` is True
    (the default), and ``ANY_SCENARIO`` otherwise. Every caller converts
    states through ``state_key`` so that training, evaluation and attack
    evolution always address the same table entries.
    """

    def __init__(
        self,
        alpha=0.1,
        gamma=0.95,
        epsilon=1.0,
        epsilon_min=0.05,
        epsilon_decay=0.995,
        seed=42,
        scenario_aware=True,
        feedback_mode="full",
        collapse_defense_state=False,
    ):
        if not 0 < alpha <= 1:
            raise ValueError("alpha must be in (0, 1]")

        if not 0 <= gamma <= 1:
            raise ValueError("gamma must be in [0, 1]")

        if not 0 <= epsilon <= 1:
            raise ValueError("epsilon must be in [0, 1]")

        if not 0 <= epsilon_min <= epsilon:
            raise ValueError("epsilon_min must be between 0 and epsilon")

        if not 0 < epsilon_decay <= 1:
            raise ValueError("epsilon_decay must be in (0, 1]")

        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self.epsilon_min = epsilon_min
        self.epsilon_decay = epsilon_decay
        self.scenario_aware = scenario_aware
        if feedback_mode not in ("full", "feedback_ablation"):
            raise ValueError("feedback_mode must be 'full' or 'feedback_ablation'")
        self.feedback_mode = feedback_mode
        self.collapse_defense_state = bool(collapse_defense_state)

        self.rng = random.Random(seed)
        self.q_table = {}
        self.last_selection = {}

    def state_key(self, state):
        """Convert a simulation state or a 4-tuple into the table key."""
        if hasattr(state, "current_node"):
            scenario = state.scenario_name
            node = state.current_node
            previous_outcome = bool(getattr(state, "defense_mode", False))
            steps = getattr(state, "progress_steps", state.steps)
        else:
            if len(state) != 4:
                raise ValueError(
                "State must be (scenario, node, defense_mode, progress_steps); "
                    f"got {tuple(state)!r}"
                )
            scenario, node, previous_outcome, steps = state

        if not self.scenario_aware:
            scenario = ANY_SCENARIO

        # The ablation removes the persistent detection signal from the Q state.
        # Physical blocks still prevent progress and remain observable through
        # the unchanged transition dynamics.
        if self.feedback_mode == "feedback_ablation" or self.collapse_defense_state:
            previous_outcome = False

        return (scenario, node, previous_outcome, steps)

    def select_action(self, state, available_actions, training=True):
        if not available_actions:
            raise ValueError("available_actions cannot be empty")

        state_key = self.state_key(state)

        if training and self.rng.random() < self.epsilon:
            action = self.rng.choice(available_actions)
            self.last_selection = {"reason": "epsilon_exploration", "action": action}
            return action

        q_values = [
            self.q_table.get((state_key, action), 0.0)
            for action in available_actions
        ]

        max_q = max(q_values)

        best_actions = [
            action
            for action, q_value in zip(available_actions, q_values)
            if q_value == max_q
        ]

        action = self.rng.choice(best_actions)
        self.last_selection = {
            "reason": "greedy_tie_break" if len(best_actions) > 1 else "greedy_q_maximum",
            "action": action,
            "tie": len(best_actions) > 1,
            "best_actions": list(best_actions),
        }
        return action

    def get_q_values(self, state, available_actions):
        state_key = self.state_key(state)

        return {
            action: self.q_table.get((state_key, action), 0.0)
            for action in available_actions
        }

    def update(
        self,
        state,
        action,
        reward,
        next_state,
        next_available_actions,
        done,
    ):
        """Apply one Q-learning update for the transition actually taken.

        For terminal transitions (``done=True``) the target is the reward
        alone. For non-terminal transitions it is
        ``reward + gamma * max_a' Q(next_state, a')``.
        """
        state_key = self.state_key(state)
        next_state_key = self.state_key(next_state)

        current_q = self.q_table.get((state_key, action), 0.0)

        if done or not next_available_actions:
            future_q = 0.0
        else:
            future_q = max(
                self.q_table.get((next_state_key, next_action), 0.0)
                for next_action in next_available_actions
            )

        target = reward + self.gamma * future_q
        new_q = current_q + self.alpha * (target - current_q)

        self.q_table[(state_key, action)] = new_q

        return new_q

    def decay_epsilon(self):
        self.epsilon = max(
            self.epsilon_min,
            self.epsilon * self.epsilon_decay,
        )
        return self.epsilon

    def save(self, path):
        data = []

        for (state, action), value in sorted(
            self.q_table.items(), key=lambda item: repr(item[0])
        ):
            data.append({
                "state": list(state),
                "action": action,
                "value": value,
            })

        output_path = Path(path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with output_path.open("w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)

    def load(self, path):
        input_path = Path(path)

        with input_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        loaded_table = {}

        for item in data:
            state = tuple(item["state"])

            if len(state) != 4:
                raise ValueError(
                    f"Q-table {input_path} contains a legacy state key "
                    f"{state!r} without the scenario field. It cannot be "
                    "used with the current state format; retrain the agent "
                    "to produce a compatible Q-table."
                )

            action = item["action"]
            value = float(item["value"])

            loaded_table[(state, action)] = value

        self.q_table = loaded_table
