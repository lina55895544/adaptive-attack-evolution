import unittest

from src.metrics import calculate_metrics


EPISODES = [
    {"episode": 1, "steps": 4, "total_reward": 14.0,
     "final_node": "database", "status": "terminated"},
    {"episode": 2, "steps": 3, "total_reward": -5.0,
     "final_node": "web_server", "status": "terminated"},
    {"episode": 3, "steps": 4, "total_reward": 9.0,
     "final_node": "database", "status": "terminated"},
    {"episode": 4, "steps": 4, "total_reward": 1.0,
     "final_node": "database", "status": "terminated"},
]

EVENTS = [
    {"episode": 1, "outcome": "DETECTED", "detected": True,
     "episode_status": "active"},
    {"episode": 2, "outcome": "BLOCKED", "detected": True,
     "episode_status": "terminated", "terminal_reason": "blocked"},
    {"episode": 3, "outcome": "NOT_DETECTED", "detected": False,
     "episode_status": "terminated"},
]


class TestCalculateMetrics(unittest.TestCase):

    def test_metrics_on_known_episodes(self):
        metrics = calculate_metrics(EPISODES, EVENTS)

        self.assertAlmostEqual(metrics["success_rate"], 75.0)
        self.assertAlmostEqual(metrics["average_reward"], 19.0 / 4)
        self.assertAlmostEqual(metrics["average_steps"], 15.0 / 4)
        self.assertEqual(metrics["detection_count"], 2)
        self.assertAlmostEqual(metrics["blocked_termination_rate"], 25.0)

    def test_blocked_rate_counts_episodes_not_events(self):
        events = EVENTS + [
            {"episode": 2, "outcome": "BLOCKED", "detected": True,
             "episode_status": "terminated", "terminal_reason": "blocked"},
        ]

        metrics = calculate_metrics(EPISODES, events)

        self.assertAlmostEqual(metrics["blocked_termination_rate"], 25.0)

    def test_safety_cap_after_block_is_not_block_termination(self):
        episodes = [dict(EPISODES[1], terminal_reason="max_decisions")]
        events = [{"episode": 2, "outcome": "BLOCKED", "detected": True,
                   "episode_status": "terminated", "terminal_reason": "max_decisions"}]
        metrics = calculate_metrics(episodes, events)
        self.assertEqual(metrics["blocked_termination_rate"], 0.0)
        self.assertEqual(metrics["blocked_transitions"], 1)
        self.assertEqual(metrics["attempts_with_block"], 1)

    def test_empty_episode_list_is_rejected(self):
        with self.assertRaises(ValueError):
            calculate_metrics([], [])


if __name__ == "__main__":
    unittest.main()
