"""Single reward function shared by training, evaluation and attack evolution.

Reward is assigned to the transition that was actually attempted:

* BLOCKED          -> -5.0  (transition rejected, attempt terminates)
* DETECTED         -> -1.0  (transition allowed, but the defense saw it)
* NOT_DETECTED     -> +1.0  (transition allowed, unseen by the defense)
* allowed transition into the database -> +10.0 bonus on top of the above

A blocked transition never reaches its destination, so it never receives
the database bonus.
"""

from src.defense_model import DefenseOutcome


BLOCKED_REWARD = -5.0
DETECTED_REWARD = -1.0
NOT_DETECTED_REWARD = 1.0
TARGET_BONUS = 10.0

TARGET_NODE = "database"


def transition_reward(outcome, transition_allowed, next_node):
    """Return the reward for one attempted transition."""
    if outcome == DefenseOutcome.BLOCKED:
        reward = BLOCKED_REWARD
    elif outcome == DefenseOutcome.DETECTED:
        reward = DETECTED_REWARD
    elif outcome == DefenseOutcome.NOT_DETECTED:
        reward = NOT_DETECTED_REWARD
    else:
        raise ValueError(f"Unsupported defense outcome: {outcome}")

    if transition_allowed and next_node == TARGET_NODE:
        reward += TARGET_BONUS

    return reward
