
import random


# Explicit deterministic preference shared across topologies. When a preferred
# action is unavailable, the lexicographically first legal action is selected.
FIXED_ACTION_PREFERENCE = {
    "attacker": "internet",
    "internet": "web_server",
    "web_server": "authentication_server",
    "mail_server": "authentication_server",
    "authentication_server": "application_server",
    "application_server": "internal_server",
    "internal_server": "database",
    "file_server": "database",
    "server_b": "database",
}


class RandomBaselinePolicy:
    def __init__(self, seed=42):
        self.rng = random.Random(seed)

    def select_action(self, state, available_actions):
        if not available_actions:
            raise ValueError("No available actions")

        return self.rng.choice(available_actions)



class FixedBaselinePolicy:
    def select_action(self, state, available_actions):
        if not available_actions:
            raise ValueError("No available actions")
        node = (state.current_node if hasattr(state, "current_node") else
                state[1] if isinstance(state, (tuple, list)) and len(state) > 1 else None)
        preferred = FIXED_ACTION_PREFERENCE.get(node)
        if preferred in available_actions:
            return preferred
        return sorted(available_actions)[0]
