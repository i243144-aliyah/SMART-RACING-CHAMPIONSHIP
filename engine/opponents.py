"""Deterministic route choices for the three Section 4.4 opponents."""

from __future__ import annotations

from algorithms.shortest_paths import dijkstra
from engine.resources import simulate_route_resources
from engine.routing import plan_checkpoint_route
from models.costs import CostModel, CostWeights
from models.graph import EdgeStatus, TrackGraph, VertexType
from models.race import RacerState, StrategyType
from models.resources import DEFAULT_RESOURCE_RULES, ResourceRules


DISTANCE_COST_MODEL = CostModel(weights=CostWeights(1.0, 0.0, 0.0, 0.0, 0.0))


def plan_opponent_route(
    graph: TrackGraph,
    racer: RacerState,
    checkpoint_ids: tuple[int, ...],
    finish_id: int,
    start_id: int,
    balanced_cost: CostModel,
    *,
    designated_shortcut_edge_id: int | None = None,
    resource_rules: ResourceRules = DEFAULT_RESOURCE_RULES,
) -> tuple[int, ...]:
    """Return a deterministic legal route for one opponent strategy."""
    if racer.returning_to_start:
        result = dijkstra(
            graph,
            racer.current_vertex_id,
            start_id,
            DISTANCE_COST_MODEL
            if racer.strategy is StrategyType.MINIMUM_DISTANCE
            else balanced_cost,
        )
        return result.edge_ids if result.found else ()

    station_route = plan_refuel_route(
        graph,
        racer,
        balanced_cost,
        resource_rules=resource_rules,
    )
    if station_route:
        return station_route

    if racer.strategy is StrategyType.SHORTCUT_FIRST:
        shortcut_route = _shortcut_first_route(
            graph,
            racer,
            balanced_cost,
            designated_shortcut_edge_id,
        )
        if shortcut_route:
            return shortcut_route

    remaining = checkpoint_ids[racer.next_checkpoint_index :]
    cost_model = (
        DISTANCE_COST_MODEL
        if racer.strategy is StrategyType.MINIMUM_DISTANCE
        else balanced_cost
    )
    plan = plan_checkpoint_route(
        graph,
        racer.current_vertex_id,
        remaining,
        finish_id,
        cost_model,
    )
    return plan.edge_ids if plan.found else ()


def plan_refuel_route(
    graph: TrackGraph,
    racer: RacerState,
    cost_model: CostModel,
    *,
    resource_rules: ResourceRules = DEFAULT_RESOURCE_RULES,
    require_below_quarter: bool = True,
) -> tuple[int, ...]:
    if require_below_quarter and racer.fuel >= 25.0:
        return ()
    candidates: list[tuple[float, int, tuple[int, ...]]] = []
    for vertex in graph.vertices():
        if vertex.type is not VertexType.FUEL_STATION or not vertex.active:
            continue
        result = dijkstra(
            graph,
            racer.current_vertex_id,
            vertex.id,
            DISTANCE_COST_MODEL
            if racer.strategy is StrategyType.MINIMUM_DISTANCE
            else cost_model,
        )
        if result.found and result.edge_ids and simulate_route_resources(
            graph,
            result.edge_ids,
            racer.current_vertex_id,
            starting_fuel=racer.fuel,
            rules=resource_rules,
            cost_model=(
                DISTANCE_COST_MODEL
                if racer.strategy is StrategyType.MINIMUM_DISTANCE
                else cost_model
            ),
        ).feasible:
            candidates.append((result.scalar_cost, vertex.id, result.edge_ids))
    if not candidates:
        return ()
    chosen = candidates[0]
    for candidate in candidates[1:]:
        if racer.strategy is StrategyType.MINIMUM_DISTANCE:
            if (candidate[0], candidate[1]) < (chosen[0], chosen[1]):
                chosen = candidate
        elif candidate[1] < chosen[1]:
            chosen = candidate
    return chosen[2]


def _shortcut_first_route(
    graph: TrackGraph,
    racer: RacerState,
    cost_model: CostModel,
    designated_shortcut_edge_id: int | None,
) -> tuple[int, ...]:
    if racer.used_shortcut_lap == racer.lap:
        return ()
    shortcut = (
        graph.edge(designated_shortcut_edge_id)
        if designated_shortcut_edge_id is not None
        else None
    )
    if shortcut is None:
        for edge in graph.edges():
            if edge.is_shortcut:
                shortcut = edge
                break
    if shortcut is None or shortcut.status is EdgeStatus.BLOCKED:
        return ()
    approach = dijkstra(
        graph,
        racer.current_vertex_id,
        shortcut.from_id,
        cost_model,
    )
    if not approach.found:
        return ()
    if not any(
        arc.edge_id == shortcut.id and arc.to_id == shortcut.to_id
        for arc in graph.neighbors(shortcut.from_id)
    ):
        return ()
    return (*approach.edge_ids, shortcut.id)

