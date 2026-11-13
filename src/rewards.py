"""Single reward function shared by training, evaluation and attack evolution.

Reward is assigned to the transition that was actually attempted:

* BLOCKED          -> -5.0  (transition rejected; attempt continues)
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


def transition_reward(outcome, transition_allowed, next_node, feedback_mode="full"):
    """Return the reward for one attempted transition."""
    return sum(reward_components(outcome, transition_allowed, next_node, feedback_mode).values())


def reward_components(outcome, transition_allowed, next_node, feedback_mode="full"):
    """Return named reward terms so an event log can audit the total."""
    if outcome == DefenseOutcome.BLOCKED:
        base = BLOCKED_REWARD
    elif outcome == DefenseOutcome.DETECTED:
        base = DETECTED_REWARD
    elif outcome == DefenseOutcome.NOT_DETECTED:
        base = NOT_DETECTED_REWARD
    else:
        raise ValueError(f"Unsupported defense outcome: {outcome}")

    if feedback_mode not in ("full", "feedback_ablation"):
        raise ValueError("feedback_mode must be 'full' or 'feedback_ablation'")
    if feedback_mode == "feedback_ablation":
        base = 0.0
    target_bonus = TARGET_BONUS if transition_allowed and next_node == TARGET_NODE else 0.0
    return {"defense_outcome": base, "target_reached_bonus": target_bonus}
