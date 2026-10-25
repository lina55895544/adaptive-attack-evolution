
def calculate_metrics(episode_results, event_records):
    """Calculate performance metrics for simulation episodes.

    Units:
    - success_rate: percent of episodes whose final node is the database.
    - average_reward: mean total reward per episode (reward units).
    - average_steps: mean number of attempted transitions per episode.
    - detection_count: number of transitions (events) with ``detected``
      True, counting both DETECTED and BLOCKED outcomes. This is a count
      of events, not of episodes.
    - blocked_termination_rate: percent of episodes ended by a BLOCKED
      transition.
    """

    if not episode_results:
        raise ValueError("No episode results provided")

    total_episodes = len(episode_results)

    # Count episodes where the attacker reached the database.
    successful = sum(
        1 for episode in episode_results
        if episode["final_node"] == "database"
    )

    # Calculate average reward per episode.
    average_reward = sum(
        episode["total_reward"]
        for episode in episode_results
    ) / total_episodes

    # Calculate average number of steps.
    average_steps = sum(
        episode["steps"]
        for episode in episode_results
    ) / total_episodes

    # Count detected actions.
    detection_count = sum(
        1 for event in event_records
        if event["detected"]
    )

    # Count episodes that ended because of blocking.
    blocked_episodes = {
        event["episode"]
        for event in event_records
        if event["outcome"] == "BLOCKED"
        and event["episode_status"] == "terminated"
    }

    return {
        "success_rate": successful / total_episodes * 100,
        "average_reward": average_reward,
        "average_steps": average_steps,
        "detection_count": detection_count,
        "blocked_termination_rate": (
            len(blocked_episodes) / total_episodes * 100
        ),
    }
