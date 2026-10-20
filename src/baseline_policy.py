
import random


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

        return available_actions[0]
