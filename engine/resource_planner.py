"""Physically validated pickup and refuelling recommendations."""

from __future__ import annotations

from dataclasses import dataclass
from math import ceil, isfinite
from typing import Literal

from algorithms.dp import knapsack_01
from algorithms.greedy import greedy_select
from algorithms.selection import SelectionItem, SelectionResult
from algorithms.shortest_paths import dijkstra
from engine.resources import (
    RefuelResult,
    RouteResourceResult,
    collect_nitro,
    refuel_at_station,
    simulate_route_resources,
)
from engine.routing import RoutePlan, plan_checkpoint_route
from models.costs import CostModel
from models.graph import TrackGraph, VertexType
from models.resources import DEFAULT_RESOURCE_RULES, ResourceRules


SelectionMethod = Literal["dp", "greedy"]


@dataclass(frozen=True, slots=True)
class PickupBudget:
    """Integer detour-time budget; it is not fuel, nitro, or physical time state."""

    capacity: int
    unit_seconds: float = 0.1
    interpretation: str = "integer units of round-trip detour time"

    def __post_init__(self) -> None:
        if isinstance(self.capacity, bool) or not isinstance(self.capacity, int) or self.capacity < 0:
            raise ValueError("pickup budget capacity must be a non-negative integer")
        if (
            isinstance(self.unit_seconds, bool)
            or not isinstance(self.unit_seconds, (int, float))
            or not isfinite(float(self.unit_seconds))
            or self.unit_seconds <= 0
        ):
            raise ValueError("unit_seconds must be a positive finite number")


@dataclass(frozen=True, slots=True)
class PickupRequest:
    vertex_id: int
    benefit: int

    def __post_init__(self) -> None:
        if isinstance(self.vertex_id, bool) or not isinstance(self.vertex_id, int) or self.vertex_id < 0:
            raise ValueError("pickup vertex_id must be a non-negative integer")
        if isinstance(self.benefit, bool) or not isinstance(self.benefit, int) or self.benefit < 0:
            raise ValueError("pickup benefit must be a non-negative integer")


@dataclass(frozen=True, slots=True)
class RejectedPickup:
    vertex_id: int
    reason: str


@dataclass(frozen=True, slots=True)
class _CandidateRoute:
    item: SelectionItem
    outbound_path: tuple[int, ...]
    outbound_edges: tuple[int, ...]
    return_path: tuple[int, ...]
    return_edges: tuple[int, ...]
    detour_time: float


@dataclass(frozen=True, slots=True)
class PickupRecommendation:
    method: SelectionMethod
    accepted: bool
    budget: PickupBudget
    selection: SelectionResult
    rejected_pickups: tuple[RejectedPickup, ...]
    base_route: RoutePlan
    path: tuple[int, ...]
    edge_ids: tuple[int, ...]
    route_resources: RouteResourceResult | None
    ending_nitro_charges: int
    rejection_reason: str | None = None


def recommend_nitro_pickups(
    graph: TrackGraph,
    current_vertex_id: int,
    remaining_checkpoint_ids: tuple[int, ...],
    finish_id: int,
    requests: tuple[PickupRequest, ...],
    budget: PickupBudget,
    cost_model: CostModel,
    *,
    starting_fuel: float,
    starting_nitro_charges: int,
    method: SelectionMethod = "dp",
    rules: ResourceRules = DEFAULT_RESOURCE_RULES,
) -> PickupRecommendation:
    """Select active reachable pickups and verify the resulting physical route.

    To keep one-dimensional Knapsack honest, each item cost is a conservative
    round trip from the racer's current vertex, measured only in integer detour
    time units. Candidate detours that touch a remaining checkpoint or lap
    boundary are rejected so they cannot silently alter checkpoint state. Fuel
    and nitro capacity remain separate feasibility constraints checked after
    selection; they are never folded into the scalar budget.
    """
    if method not in {"dp", "greedy"}:
        raise ValueError("method must be 'dp' or 'greedy'")
    if len({request.vertex_id for request in requests}) != len(requests):
        raise ValueError("pickup requests must have unique vertex IDs")
    base_route = plan_checkpoint_route(
        graph,
        current_vertex_id,
        remaining_checkpoint_ids,
        finish_id,
        cost_model,
    )
    if not base_route.found:
        raise ValueError("cannot recommend pickups when the required route is unreachable")

    protected = set(remaining_checkpoint_ids)
    protected.add(finish_id)
    candidates: list[_CandidateRoute] = []
    rejected: list[RejectedPickup] = []
    for request in requests:
        try:
            pickup = graph.vertex(request.vertex_id)
        except KeyError:
            rejected.append(RejectedPickup(request.vertex_id, "pickup vertex does not exist"))
            continue
        if pickup.type is not VertexType.NITRO_PICKUP:
            rejected.append(RejectedPickup(request.vertex_id, "vertex is not a nitro pickup"))
            continue
        if not pickup.active:
            rejected.append(RejectedPickup(request.vertex_id, "nitro pickup is unavailable"))
            continue
        if starting_nitro_charges >= rules.nitro_capacity:
            rejected.append(RejectedPickup(request.vertex_id, "nitro capacity is already full"))
            continue
        outbound = dijkstra(graph, current_vertex_id, request.vertex_id, cost_model)
        returning = dijkstra(graph, request.vertex_id, current_vertex_id, cost_model)
        if not outbound.found or not returning.found:
            rejected.append(RejectedPickup(request.vertex_id, "pickup lacks a reachable round trip"))
            continue
        detour_vertices = (*outbound.path[1:], *returning.path[1:-1])
        if any(vertex_id in protected for vertex_id in detour_vertices):
            rejected.append(
                RejectedPickup(request.vertex_id, "detour would alter checkpoint/lap progress")
            )
            continue
        detour_time = outbound.estimated_time + returning.estimated_time
        integer_cost = max(0, ceil(detour_time / budget.unit_seconds - 1e-12))
        candidates.append(
            _CandidateRoute(
                item=SelectionItem(request.vertex_id, integer_cost, request.benefit),
                outbound_path=outbound.path,
                outbound_edges=outbound.edge_ids,
                return_path=returning.path,
                return_edges=returning.edge_ids,
                detour_time=detour_time,
            )
        )

    items = tuple(candidate.item for candidate in candidates)
    selection = (
        knapsack_01(items, budget.capacity)
        if method == "dp"
        else greedy_select(items, budget.capacity)
    )
    available_slots = rules.nitro_capacity - starting_nitro_charges
    candidate_by_id = {candidate.item.id: candidate for candidate in candidates}
    chosen = tuple(candidate_by_id[item.id] for item in selection.selected_items)
    path: list[int] = [current_vertex_id]
    edge_ids: list[int] = []
    for candidate in chosen:
        path.extend(candidate.outbound_path[1:])
        edge_ids.extend(candidate.outbound_edges)
        path.extend(candidate.return_path[1:])
        edge_ids.extend(candidate.return_edges)
    path.extend(base_route.path[1:])
    edge_ids.extend(base_route.edge_ids)

    if len(chosen) > available_slots:
        return PickupRecommendation(
            method,
            False,
            budget,
            selection,
            tuple(rejected),
            base_route,
            tuple(path),
            tuple(edge_ids),
            None,
            starting_nitro_charges,
            "selected pickups exceed nitro capacity; capacity is not part of the scalar budget",
        )
    resources = simulate_route_resources(
        graph,
        tuple(edge_ids),
        current_vertex_id,
        starting_fuel=starting_fuel,
        starting_nitro_charges=starting_nitro_charges,
        rules=rules,
        cost_model=cost_model,
    )
    if not resources.feasible:
        return PickupRecommendation(
            method,
            False,
            budget,
            selection,
            tuple(rejected),
            base_route,
            tuple(path),
            tuple(edge_ids),
            resources,
            starting_nitro_charges,
            resources.failure_reason,
        )
    ending_nitro = starting_nitro_charges
    for candidate in chosen:
        ending_nitro = collect_nitro(
            graph.vertex(candidate.item.id), ending_nitro, rules=rules
        )
    return PickupRecommendation(
        method=method,
        accepted=True,
        budget=budget,
        selection=selection,
        rejected_pickups=tuple(rejected),
        base_route=base_route,
        path=tuple(path),
        edge_ids=tuple(edge_ids),
        route_resources=resources,
        ending_nitro_charges=ending_nitro,
    )


def validate_refuel_decision(
    graph: TrackGraph,
    route: RoutePlan,
    station_id: int,
    current_fuel: float,
    purchase: float,
    *,
    rules: ResourceRules = DEFAULT_RESOURCE_RULES,
) -> RefuelResult:
    """Accept refuelling only when the racer can physically reach the station.

    ``current_fuel`` is the fuel at the start of ``route``. The purchase is
    applied to simulated arrival fuel, not to the pre-route tank level.
    """
    if not route.found:
        raise ValueError("route is unreachable")
    if station_id not in route.path:
        raise ValueError("fuel station is not on the reachable route")
    station_index = route.path.index(station_id)
    prefix = route.edge_ids[:station_index]
    arrival = simulate_route_resources(
        graph,
        prefix,
        route.path[0],
        starting_fuel=current_fuel,
        rules=rules,
    )
    if not arrival.feasible:
        raise ValueError("fuel station is on the route but cannot be reached with current fuel")
    return refuel_at_station(
        graph.vertex(station_id), arrival.remaining_fuel, purchase, rules=rules
    )

