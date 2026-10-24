
import random
import json
from pathlib import Path


class QLearningAgent:
    def __init__(
        self,
        alpha=0.1,
        gamma=0.95,
        epsilon=1.0,
        epsilon_min=0.05,
        epsilon_decay=0.995,
        seed=42,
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

        self.rng = random.Random(seed)
        self.q_table = {}

    def _state_key(self, state):
        """Convert a simulation state into a consistent, hashable key."""
        if hasattr(state, "current_node"):
            return (

                getattr(state, "scenario_name", "balanced"),
                state.current_node,
                state.previous_outcome,
                state.steps,
            )

        return tuple(state)

    def select_action(self, state, available_actions, training=True):
        if not available_actions:
            raise ValueError("available_actions cannot be empty")

        state_key = self._state_key(state)

        if training and self.rng.random() < self.epsilon:
            return self.rng.choice(available_actions)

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

        return self.rng.choice(best_actions)

    def get_q_values(self, state, available_actions):
        state_key = self._state_key(state)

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
        state_key = self._state_key(state)
        next_state_key = self._state_key(next_state)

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

        for (state, action), value in self.q_table.items():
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
            action = item["action"]
            value = float(item["value"])

            loaded_table[(state, action)] = value

        self.q_table = loaded_table
