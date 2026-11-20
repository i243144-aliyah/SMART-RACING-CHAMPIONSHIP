"""Rendering-independent simulation and championship rules."""

from engine.checkpoints import CheckpointProgress, advance_checkpoint_progress
from engine.championship import (
    POSITION_POINTS,
    Championship,
    compare_championship_standings,
    compare_race_performances,
    performances_from_snapshot,
    score_race,
)
from engine.events import EventBatchResult, EventEngine, EventQueue
from engine.resource_planner import (
    PickupBudget,
    PickupRecommendation,
    PickupRequest,
    recommend_nitro_pickups,
    validate_refuel_decision,
)
from engine.resources import (
    EdgeTraversalResult,
    RefuelResult,
    RouteResourceResult,
    calculate_edge_traversal,
    collect_nitro,
    refuel_at_station,
    simulate_route_resources,
)
from engine.routing import RoutePlan, plan_checkpoint_route
from engine.race import RaceEngine, run_headless_demo

__all__ = [
    "CheckpointProgress",
    "Championship",
    "EdgeTraversalResult",
    "EventBatchResult",
    "EventEngine",
    "EventQueue",
    "PickupBudget",
    "POSITION_POINTS",
    "PickupRecommendation",
    "PickupRequest",
    "RefuelResult",
    "RoutePlan",
    "RouteResourceResult",
    "RaceEngine",
    "advance_checkpoint_progress",
    "calculate_edge_traversal",
    "compare_championship_standings",
    "compare_race_performances",
    "collect_nitro",
    "plan_checkpoint_route",
    "performances_from_snapshot",
    "recommend_nitro_pickups",
    "refuel_at_station",
    "simulate_route_resources",
    "validate_refuel_decision",
    "run_headless_demo",
    "score_race",
]

