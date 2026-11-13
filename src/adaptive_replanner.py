"""Feedback-driven, receding-horizon route planning for simulated AAE runs.

Candidate routes are simple directed paths from the current node to Database.
Each is ranked by a discounted sum of the trained Q-values along that route.
This sum is a planning heuristic, not a calibrated return estimate, because
the Q-values already include downstream value.

An edge blocked in the current attempt is temporarily avoided whenever at
least one simple Database route remains without any such edge. If every
remaining route uses a blocked edge, routes are re-enabled and receive a
penalty of 5 points per prior block on that route. The environment's decision
limit bounds retries. Only observed blocks affect this rule.
"""

from dataclasses import dataclass

import networkx as nx


BLOCKED_EDGE_RETRY_PENALTY = 5.0
MAX_RECORDED_ROUTE_SCORES = 5


@dataclass
class RoutePlan:
    route: tuple
    q_best_route: tuple
    score: float
    q_best_score: float
    candidates: list
    avoided_edges: tuple
    retry_fallback: bool
    planning_tie_break: bool

    @property
    def avoidance_active(self):
        return bool(self.avoided_edges) and not self.retry_fallback


class AdaptiveReplanner:
    """Rank legal simple continuations using Q-values and observed blocks."""

    def __init__(self, agent, graph, target="database", avoid_blocked_edges=True):
        self.agent = agent
        self.graph = graph
        self.target = target
        self.avoid_blocked_edges = bool(avoid_blocked_edges)
        self.blocked_edge_counts = {}

    def reset_attempt(self):
        """Clear temporary block avoidance at the start of each attempt."""
        self.blocked_edge_counts = {}

    def observe_block(self, from_node, to_node):
        edge = (from_node, to_node)
        self.blocked_edge_counts[edge] = self.blocked_edge_counts.get(edge, 0) + 1

    def plan(self, state):
        """Return the best currently supported simple route, or ``None``.

        The planner considers only observed topology and the agent's current
        Q-table. Hypothetical future states hold the current observed defense
        bit constant and advance progress by one for each route edge.
        """
        current = state.current_node
        if current == self.target:
            return None
        if current not in self.graph or self.target not in self.graph:
            return None

        paths = [tuple(path) for path in nx.all_simple_paths(
            self.graph, source=current, target=self.target,
        )]
        if not paths:
            return None

        scored = [
            {"route": path, "q_score": self._route_q_score(path, state)}
            for path in paths
        ]
        q_best_score = max(row["q_score"] for row in scored)
        q_best_route = min(
            row["route"] for row in scored if row["q_score"] == q_best_score
        )

        unblocked = [
            row for row in scored
            if not any(edge in self.blocked_edge_counts
                       for edge in zip(row["route"], row["route"][1:]))
        ] if self.avoid_blocked_edges else scored
        retry_fallback = self.avoid_blocked_edges and not unblocked
        eligible = unblocked if unblocked else scored
        for row in eligible:
            row["retry_penalty"] = sum(
                BLOCKED_EDGE_RETRY_PENALTY * self.blocked_edge_counts.get(edge, 0)
                for edge in zip(row["route"], row["route"][1:])
            ) if retry_fallback else 0.0
            row["score"] = row["q_score"] - row["retry_penalty"]

        best_score = max(row["score"] for row in eligible)
        best_rows = sorted(
            (row for row in eligible if row["score"] == best_score),
            key=lambda row: row["route"],
        )
        tie_break = len(best_rows) > 1
        selected = (self.agent.rng.choice(best_rows) if tie_break else best_rows[0])

        excluded_edges = {
            edge
            for row in scored
            if row not in unblocked
            for edge in zip(row["route"], row["route"][1:])
            if edge in self.blocked_edge_counts
        }
        avoided_edges = tuple(sorted(excluded_edges)) if not retry_fallback else ()
        ranked = sorted(
            eligible,
            key=lambda row: (-row["score"], row["route"]),
        )[:MAX_RECORDED_ROUTE_SCORES]
        candidates = [
            {
                "route": list(row["route"]),
                "q_score": row["q_score"],
                "retry_penalty": row["retry_penalty"],
                "score": row["score"],
            }
            for row in ranked
        ]

        return RoutePlan(
            route=selected["route"],
            q_best_route=q_best_route,
            score=selected["score"],
            q_best_score=q_best_score,
            candidates=candidates,
            avoided_edges=avoided_edges,
            retry_fallback=retry_fallback,
            planning_tie_break=tie_break,
        )

    def _route_q_score(self, route, state):
        score = 0.0
        for offset, (node, action) in enumerate(zip(route, route[1:])):
            hypothetical = (
                state.scenario_name,
                node,
                state.defense_mode,
                state.progress_steps + offset,
            )
            key = self.agent.state_key(hypothetical)
            q_value = self.agent.q_table.get((key, action), 0.0)
            score += (self.agent.gamma ** offset) * q_value
        return score
