"""Authoritative fuel, refuelling, nitro, and route-resource calculations."""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite

from models.costs import CostModel
from models.graph import Edge, TrackGraph, Vertex, VertexType
from models.resources import DEFAULT_RESOURCE_RULES, ResourceRules, edge_fuel_required


@dataclass(frozen=True, slots=True)
class EdgeTraversalResult:
    edge_id: int
    normal_time: float
    actual_time: float
    base_fuel: float
    fuel_used: float
    boosted_fraction: float
    nitro_seconds_used: float
    nitro_seconds_remaining: float


@dataclass(frozen=True, slots=True)
class RouteResourceResult:
    feasible: bool
    start_vertex_id: int
    end_vertex_id: int
    starting_fuel: float
    remaining_fuel: float
    fuel_used: float
    remaining_nitro_charges: int
    nitro_seconds_remaining: float
    total_time: float
    traversals: tuple[EdgeTraversalResult, ...]
    failure_edge_id: int | None = None
    failure_reason: str | None = None


@dataclass(frozen=True, slots=True)
class RefuelResult:
    station_id: int
    starting_fuel: float
    purchased_fuel: float
    ending_fuel: float
    stop_time: float


def _validate_non_negative_finite(value: float, name: str) -> float:
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not isfinite(float(value))
        or value < 0
    ):
        raise ValueError(f"{name} must be a non-negative finite number")
    return float(value)


def calculate_edge_traversal(
    edge: Edge,
    *,
    nitro_seconds_remaining: float = 0.0,
    normal_time: float | None = None,
    rules: ResourceRules = DEFAULT_RESOURCE_RULES,
) -> EdgeTraversalResult:
    """Calculate time/fuel when an active nitro window covers part of an edge.

    Progress is proportional to speed. During ``boost_seconds`` the car covers
    ``boost_seconds * speed_multiplier / normal_time`` of the edge and that
    exact fraction receives the nitro fuel multiplier. Any remaining edge
    fraction uses normal time and fuel. A window longer than this edge carries
    its unused seconds to the next edge.
    """
    remaining_window = _validate_non_negative_finite(
        nitro_seconds_remaining, "nitro_seconds_remaining"
    )
    effective_normal_time = edge.base_time if normal_time is None else normal_time
    effective_normal_time = _validate_non_negative_finite(
        effective_normal_time, "normal_time"
    )
    base_fuel = edge_fuel_required(edge, rules)
    if effective_normal_time == 0 or remaining_window == 0:
        return EdgeTraversalResult(
            edge_id=edge.id,
            normal_time=effective_normal_time,
            actual_time=effective_normal_time,
            base_fuel=base_fuel,
            fuel_used=base_fuel,
            boosted_fraction=0.0,
            nitro_seconds_used=0.0,
            nitro_seconds_remaining=remaining_window,
        )

    boosted_finish_time = effective_normal_time / rules.nitro_speed_multiplier
    boost_seconds = min(remaining_window, boosted_finish_time)
    boosted_fraction = min(
        1.0,
        boost_seconds * rules.nitro_speed_multiplier / effective_normal_time,
    )
    normal_fraction = 1.0 - boosted_fraction
    actual_time = boost_seconds + normal_fraction * effective_normal_time
    fuel_used = base_fuel * (
        boosted_fraction * rules.nitro_fuel_multiplier + normal_fraction
    )
    return EdgeTraversalResult(
        edge_id=edge.id,
        normal_time=effective_normal_time,
        actual_time=actual_time,
        base_fuel=base_fuel,
        fuel_used=fuel_used,
        boosted_fraction=boosted_fraction,
        nitro_seconds_used=boost_seconds,
        nitro_seconds_remaining=max(0.0, remaining_window - boost_seconds),
    )


def simulate_route_resources(
    graph: TrackGraph,
    edge_ids: tuple[int, ...],
    start_vertex_id: int,
    *,
    starting_fuel: float,
    starting_nitro_charges: int = 0,
    nitro_activation_indices: tuple[int, ...] = (),
    rules: ResourceRules = DEFAULT_RESOURCE_RULES,
    cost_model: CostModel | None = None,
) -> RouteResourceResult:
    """Simulate a legal edge sequence without refuelling.

    A car must have enough fuel for the complete next edge before entering it.
    Nitro activations occur at edge boundaries and may span multiple edges.
    """
    graph.vertex(start_vertex_id)
    fuel = _validate_non_negative_finite(starting_fuel, "starting_fuel")
    if fuel > rules.fuel_capacity:
        raise ValueError("starting_fuel exceeds tank capacity")
    if (
        isinstance(starting_nitro_charges, bool)
        or not isinstance(starting_nitro_charges, int)
        or not 0 <= starting_nitro_charges <= rules.nitro_capacity
    ):
        raise ValueError("starting_nitro_charges is outside capacity")
    if len(set(nitro_activation_indices)) != len(nitro_activation_indices):
        raise ValueError("nitro activation indices must be unique")
    for index in nitro_activation_indices:
        if isinstance(index, bool) or not isinstance(index, int) or not 0 <= index < len(edge_ids):
            raise ValueError("nitro activation index is outside the route")

    selected_cost_model = cost_model or CostModel(resource_rules=rules)
    current = start_vertex_id
    charges = starting_nitro_charges
    active_seconds = 0.0
    total_time = 0.0
    total_fuel = 0.0
    traversals: list[EdgeTraversalResult] = []
    activation_set = set(nitro_activation_indices)

    for index, edge_id in enumerate(edge_ids):
        arc = next(
            (candidate for candidate in graph.neighbors(current) if candidate.edge_id == edge_id),
            None,
        )
        if arc is None:
            return _failed_route_result(
                start_vertex_id,
                current,
                starting_fuel,
                fuel,
                charges,
                active_seconds,
                total_time,
                tuple(traversals),
                edge_id,
                "edge is blocked, missing, or illegal from the current vertex",
            )
        if index in activation_set:
            if active_seconds > 1e-12:
                return _failed_route_result(
                    start_vertex_id,
                    current,
                    starting_fuel,
                    fuel,
                    charges,
                    active_seconds,
                    total_time,
                    tuple(traversals),
                    edge_id,
                    "cannot activate another charge while nitro is active",
                )
            if charges == 0:
                return _failed_route_result(
                    start_vertex_id,
                    current,
                    starting_fuel,
                    fuel,
                    charges,
                    active_seconds,
                    total_time,
                    tuple(traversals),
                    edge_id,
                    "no nitro charge available",
                )
            charges -= 1
            active_seconds = rules.nitro_duration

        edge = graph.edge(edge_id)
        normal_time = selected_cost_model.effective_metrics(edge).time
        traversal = calculate_edge_traversal(
            edge,
            nitro_seconds_remaining=active_seconds,
            normal_time=normal_time,
            rules=rules,
        )
        if fuel + 1e-12 < traversal.fuel_used:
            return _failed_route_result(
                start_vertex_id,
                current,
                starting_fuel,
                fuel,
                charges,
                active_seconds,
                total_time,
                tuple(traversals),
                edge_id,
                "insufficient fuel for the next edge",
            )
        fuel -= traversal.fuel_used
        total_fuel += traversal.fuel_used
        total_time += traversal.actual_time
        active_seconds = traversal.nitro_seconds_remaining
        traversals.append(traversal)
        current = arc.to_id

    return RouteResourceResult(
        feasible=True,
        start_vertex_id=start_vertex_id,
        end_vertex_id=current,
        starting_fuel=float(starting_fuel),
        remaining_fuel=max(0.0, fuel),
        fuel_used=total_fuel,
        remaining_nitro_charges=charges,
        nitro_seconds_remaining=active_seconds,
        total_time=total_time,
        traversals=tuple(traversals),
    )


def _failed_route_result(
    start_vertex_id: int,
    current_vertex_id: int,
    starting_fuel: float,
    remaining_fuel: float,
    remaining_charges: int,
    active_seconds: float,
    total_time: float,
    traversals: tuple[EdgeTraversalResult, ...],
    failure_edge_id: int,
    reason: str,
) -> RouteResourceResult:
    fuel_used = float(starting_fuel) - remaining_fuel
    return RouteResourceResult(
        feasible=False,
        start_vertex_id=start_vertex_id,
        end_vertex_id=current_vertex_id,
        starting_fuel=float(starting_fuel),
        remaining_fuel=remaining_fuel,
        fuel_used=fuel_used,
        remaining_nitro_charges=remaining_charges,
        nitro_seconds_remaining=active_seconds,
        total_time=total_time,
        traversals=traversals,
        failure_edge_id=failure_edge_id,
        failure_reason=reason,
    )


def refuel_at_station(
    station: Vertex,
    current_fuel: float,
    purchase: float,
    *,
    rules: ResourceRules = DEFAULT_RESOURCE_RULES,
) -> RefuelResult:
    """Apply one validated fuel purchase at an active fuel station."""
    fuel = _validate_non_negative_finite(current_fuel, "current_fuel")
    amount = _validate_non_negative_finite(purchase, "purchase")
    if station.type is not VertexType.FUEL_STATION:
        raise ValueError("vertex is not a fuel station")
    if not station.active:
        raise ValueError("fuel station is unavailable")
    if fuel > rules.fuel_capacity:
        raise ValueError("current_fuel exceeds tank capacity")
    if amount > rules.max_fuel_purchase:
        raise ValueError("purchase exceeds the per-stop limit")
    if fuel + amount > rules.fuel_capacity + 1e-12:
        raise ValueError("purchase exceeds tank capacity")
    return RefuelResult(
        station_id=station.id,
        starting_fuel=fuel,
        purchased_fuel=amount,
        ending_fuel=fuel + amount,
        stop_time=rules.fuel_stop_time if amount > 0 else 0.0,
    )


def collect_nitro(
    pickup: Vertex,
    current_charges: int,
    *,
    amount: int = 1,
    rules: ResourceRules = DEFAULT_RESOURCE_RULES,
) -> int:
    """Collect active pickup charges without exceeding capacity."""
    if pickup.type is not VertexType.NITRO_PICKUP:
        raise ValueError("vertex is not a nitro pickup")
    if not pickup.active:
        raise ValueError("nitro pickup is unavailable")
    if (
        isinstance(current_charges, bool)
        or not isinstance(current_charges, int)
        or not 0 <= current_charges <= rules.nitro_capacity
    ):
        raise ValueError("current_charges is outside capacity")
    if isinstance(amount, bool) or not isinstance(amount, int) or amount < 0:
        raise ValueError("amount must be a non-negative integer")
    return min(rules.nitro_capacity, current_charges + amount)

