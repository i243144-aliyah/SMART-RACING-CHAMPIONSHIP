"""Authoritative domain models."""

from models.costs import (
    CostModel,
    CostPreset,
    CostReferences,
    CostWeights,
    EffectiveEdgeMetrics,
)
from models.circuit import Circuit
from models.championship import (
    ChampionshipStanding,
    RaceAward,
    RacePerformance,
    ScoredRace,
)
from models.graph import Edge, EdgeStatus, TrackGraph, Vertex, VertexType
from models.events import Event, EventType
from models.resources import (
    DEFAULT_RESOURCE_RULES,
    ResourceRules,
    edge_fuel_required,
)
from models.race import (
    RaceCommand,
    RaceCommandType,
    RaceConfig,
    RacerSnapshot,
    RacerState,
    RaceSnapshot,
    StrategyType,
)

__all__ = [
    "CostModel",
    "CostPreset",
    "CostReferences",
    "CostWeights",
    "Circuit",
    "ChampionshipStanding",
    "DEFAULT_RESOURCE_RULES",
    "Edge",
    "EdgeStatus",
    "Event",
    "EventType",
    "EffectiveEdgeMetrics",
    "TrackGraph",
    "Vertex",
    "VertexType",
    "ResourceRules",
    "RaceCommand",
    "RaceCommandType",
    "RaceConfig",
    "RaceAward",
    "RacePerformance",
    "RacerSnapshot",
    "RacerState",
    "RaceSnapshot",
    "ScoredRace",
    "StrategyType",
    "edge_fuel_required",
]

