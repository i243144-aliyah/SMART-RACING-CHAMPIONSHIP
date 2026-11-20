"""Shared normalized route cost model.

Raw units remain available in :class:`EffectiveEdgeMetrics`; normalization is
performed only for the scalar optimization value.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from math import hypot, isfinite
from typing import Callable

from models.graph import Edge, EdgeStatus, TrackGraph
from models.resources import DEFAULT_RESOURCE_RULES, ResourceRules, edge_fuel_required


@dataclass(frozen=True, slots=True)
class CostReferences:
    """Positive reference units used to make unlike attributes dimensionless."""

    distance: float = 1000.0
    time: float = 120.0
    fuel: float = 100.0
    difficulty: float = 4.0
    obstacle: float = 5.0

    def __post_init__(self) -> None:
        for name, value in (
            ("distance", self.distance),
            ("time", self.time),
            ("fuel", self.fuel),
            ("difficulty", self.difficulty),
            ("obstacle", self.obstacle),
        ):
            if not isinstance(value, (int, float)) or isinstance(value, bool):
                raise ValueError(f"{name} reference must be a positive finite number")
            if not isfinite(float(value)) or value <= 0:
                raise ValueError(f"{name} reference must be a positive finite number")


@dataclass(frozen=True, slots=True)
class CostWeights:
    distance: float
    time: float
    fuel: float
    difficulty: float
    obstacle: float

    def __post_init__(self) -> None:
        values = (self.distance, self.time, self.fuel, self.difficulty, self.obstacle)
        if any(
            not isinstance(value, (int, float))
            or isinstance(value, bool)
            or not isfinite(float(value))
            or value < 0
            for value in values
        ):
            raise ValueError("cost weights must be finite and non-negative")


class CostPreset(str, Enum):
    BALANCED = "balanced"
    SPEED = "speed"
    ECONOMY = "economy"
    SAFETY = "safety"

    @property
    def weights(self) -> CostWeights:
        return {
            CostPreset.BALANCED: CostWeights(0.25, 0.25, 0.20, 0.15, 0.15),
            CostPreset.SPEED: CostWeights(0.15, 0.55, 0.10, 0.10, 0.10),
            CostPreset.ECONOMY: CostWeights(0.15, 0.15, 0.50, 0.10, 0.10),
            CostPreset.SAFETY: CostWeights(0.10, 0.15, 0.10, 0.35, 0.30),
        }[self]


@dataclass(frozen=True, slots=True)
class EffectiveEdgeMetrics:
    distance: float
    time: float
    fuel: float
    difficulty_penalty: float
    obstacle_penalty: float


@dataclass(frozen=True, slots=True)
class CostModel:
    """Compute effective metrics and one non-negative scalar route cost."""

    weights: CostWeights = CostPreset.BALANCED.weights
    references: CostReferences = CostReferences()
    restricted_time_multiplier: float = 1.5
    resource_rules: ResourceRules = DEFAULT_RESOURCE_RULES

    def __post_init__(self) -> None:
        if not isinstance(self.resource_rules, ResourceRules):
            raise ValueError("resource_rules must be a ResourceRules record")
        if (
            not isinstance(self.restricted_time_multiplier, (int, float))
            or isinstance(self.restricted_time_multiplier, bool)
            or not isfinite(float(self.restricted_time_multiplier))
            or self.restricted_time_multiplier < 1.0
        ):
            raise ValueError("restricted_time_multiplier must be finite and at least 1")

    @classmethod
    def from_preset(
        cls,
        preset: CostPreset,
        *,
        references: CostReferences | None = None,
        restricted_time_multiplier: float = 1.5,
        resource_rules: ResourceRules = DEFAULT_RESOURCE_RULES,
    ) -> CostModel:
        if not isinstance(preset, CostPreset):
            raise ValueError("preset must be a CostPreset")
        return cls(
            weights=preset.weights,
            references=references or CostReferences(),
            restricted_time_multiplier=restricted_time_multiplier,
            resource_rules=resource_rules,
        )

    def effective_metrics(self, edge: Edge) -> EffectiveEdgeMetrics:
        if edge.status is EdgeStatus.BLOCKED:
            raise ValueError("blocked edges are not traversable")
        time = edge.base_time
        if edge.status is EdgeStatus.RESTRICTED:
            time *= self.restricted_time_multiplier
        if edge.difficulty_modifier:
            time *= 1.0 + 0.1 * edge.difficulty_modifier
        if edge.speed_cap is not None and edge.distance > 0:
            time = max(time, edge.distance / edge.speed_cap)
        effective_difficulty = min(5, edge.difficulty + edge.difficulty_modifier)
        return EffectiveEdgeMetrics(
            distance=float(edge.distance),
            time=float(time),
            fuel=edge_fuel_required(edge, self.resource_rules),
            difficulty_penalty=float(effective_difficulty - 1),
            obstacle_penalty=float(edge.obstacle_penalty),
        )

    def edge_cost(self, edge: Edge) -> float:
        metrics = self.effective_metrics(edge)
        weights = self.weights
        refs = self.references
        return (
            weights.distance * metrics.distance / refs.distance
            + weights.time * metrics.time / refs.time
            + weights.fuel * metrics.fuel / refs.fuel
            + weights.difficulty * metrics.difficulty_penalty / refs.difficulty
            + weights.obstacle * metrics.obstacle_penalty / refs.obstacle
        )

    def consistent_euclidean_heuristic(
        self, graph: TrackGraph, target_id: int
    ) -> Callable[[int], float]:
        """Return a proven consistent lower bound, or the valid zero bound.

        A positive scale is used only when every traversable road's declared
        distance is at least its endpoint straight-line distance. The minimum
        scalar-cost-per-distance then proves consistency by the triangle
        inequality. Any zero-cost/zero-bound case safely falls back to ``h=0``.
        """
        target = graph.vertex(target_id)
        minimum_ratio = float("inf")
        saw_positive_distance = False
        for edge in graph.edges():
            if edge.status is EdgeStatus.BLOCKED:
                continue
            start = graph.vertex(edge.from_id)
            end = graph.vertex(edge.to_id)
            straight_line = hypot(start.x - end.x, start.y - end.y)
            if edge.distance + 1e-12 < straight_line:
                minimum_ratio = 0.0
                break
            if edge.distance > 0:
                saw_positive_distance = True
                ratio = self.edge_cost(edge) / edge.distance
                if ratio < minimum_ratio:
                    minimum_ratio = ratio
            elif straight_line > 0:
                minimum_ratio = 0.0
                break
        if not saw_positive_distance or minimum_ratio == float("inf"):
            minimum_ratio = 0.0
        scale = max(0.0, minimum_ratio)

        def heuristic(vertex_id: int) -> float:
            vertex = graph.vertex(vertex_id)
            return scale * hypot(vertex.x - target.x, vertex.y - target.y)

        return heuristic
