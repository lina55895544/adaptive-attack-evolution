
def calculate_metrics(episode_results, event_records):
    """Calculate performance metrics for simulation episodes.

    Units:
    - success_rate: percent of episodes whose final node is the database.
    - average_reward: mean total reward per episode (reward units).
    - average_steps / average_decisions: mean attempted actions per attempt.
    - detection_count: number of transitions (events) with ``detected``
      True, counting both DETECTED and BLOCKED outcomes. This is a count
      of events, not of episodes.
    - blocked_termination_rate: compatibility metric; percentage terminating
      specifically because of BLOCKED (normally zero in the continuing model).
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
        and event.get("terminal_reason") == "blocked"
    }
    blocked_transitions = sum(1 for event in event_records
                              if event.get("outcome") == "BLOCKED")
    decision_count = sum(int(episode.get("decision_count", episode.get("steps", 0)))
                         for episode in episode_results)
    progress_steps = sum(int(episode.get("progress_steps", episode.get("steps", 0)))
                         for episode in episode_results)
    capped_attempts = sum(1 for episode in episode_results
                          if episode.get("terminal_reason") == "max_decisions")
    # Emit a stable set of sensor columns for every policy row, even when a
    # route never reaches a protected node. This keeps evaluation CSV schemas
    # comparable across paths and Sensor C conditions.
    sensor_ids = ["Sensor A", "Sensor B", "Sensor C"]
    sensor_metrics = {}
    for sensor_id in sensor_ids:
        key = sensor_id.lower().replace(" ", "_")
        responses = [event for event in event_records if event.get("sensor_id") == sensor_id]
        sensor_metrics[f"{key}_responses"] = len(responses)
        sensor_metrics[f"{key}_detections"] = sum(bool(event.get("detected")) for event in responses)
        sensor_metrics[f"{key}_blocks"] = sum(event.get("outcome") == "BLOCKED" for event in responses)
    blocked_edges = [(e.get("from_node"), e.get("to_node")) for e in event_records
                     if e.get("outcome") == "BLOCKED"]
    edge_counts = {}
    for edge in blocked_edges:
        edge_counts[edge] = edge_counts.get(edge, 0) + 1
    repeated_blocked_edges = sum(max(0, count - 1) for count in edge_counts.values())

    return {
        "success_rate": successful / total_episodes * 100,
        "average_reward": average_reward,
        "average_steps": average_steps,
        "attempts": total_episodes,
        "decision_count": decision_count,
        "average_decisions": decision_count / total_episodes,
        "attempts_with_block": len({
            event.get("episode") for event in event_records
            if event.get("outcome") == "BLOCKED"
        }),
        "average_progress_steps": progress_steps / total_episodes,
        "max_decision_terminations": capped_attempts,
        "max_decision_termination_rate": capped_attempts / total_episodes * 100,
        "detection_count": detection_count,
        "transition_attempts": len(event_records),
        "entered_transitions": sum(bool(e.get("transition_allowed")) for e in event_records),
        "blocked_transitions": blocked_transitions,
        "unique_blocked_edges": len(set(blocked_edges)),
        "repeated_blocked_edge_attempts": repeated_blocked_edges,
        "blocked_termination_rate": (
            len(blocked_episodes) / total_episodes * 100
        ),
        **sensor_metrics,
    }
