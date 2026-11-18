"""Rendering-independent simulation and championship rules."""

from engine.checkpoints import CheckpointProgress, advance_checkpoint_progress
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

__all__ = [
    "CheckpointProgress",
    "EdgeTraversalResult",
    "PickupBudget",
    "PickupRecommendation",
    "PickupRequest",
    "RefuelResult",
    "RoutePlan",
    "RouteResourceResult",
    "advance_checkpoint_progress",
    "calculate_edge_traversal",
    "collect_nitro",
    "plan_checkpoint_route",
    "recommend_nitro_pickups",
    "refuel_at_station",
    "simulate_route_resources",
    "validate_refuel_decision",
]

