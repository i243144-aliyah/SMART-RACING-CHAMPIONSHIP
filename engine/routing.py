"""Checkpoint-aware route planning over the shared shortest-path algorithms."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from algorithms.common import (
    AlgorithmCounters,
    TraceSink,
    TraceStep,
    WeightedPathResult,
    trace_snapshot,
)
from algorithms.shortest_paths import a_star, dijkstra
from engine.checkpoints import advance_checkpoint_progress
from models.costs import CostModel
from models.graph import TrackGraph, VertexType


RoutingAlgorithm = Literal["dijkstra", "astar"]


@dataclass(frozen=True, slots=True)
class RoutePlan:
    algorithm: RoutingAlgorithm
    found: bool
    path: tuple[int, ...]
    edge_ids: tuple[int, ...]
    legs: tuple[WeightedPathResult, ...]
    credited_checkpoint_ids: tuple[int, ...]
    scalar_cost: float
    distance: float
    estimated_time: float
    fuel: float
    counters: AlgorithmCounters
    trace: tuple[TraceStep, ...] = ()


def plan_checkpoint_route(
    graph: TrackGraph,
    current_vertex_id: int,
    remaining_checkpoint_ids: tuple[int, ...],
    finish_id: int,
    cost_model: CostModel,
    *,
    algorithm: RoutingAlgorithm = "dijkstra",
    trace: TraceSink | None = None,
) -> RoutePlan:
    """Plan legs to each remaining checkpoint in order, then the finish.

    Reinvoke this function with the current graph after any closure or cost
    update. Each invocation reads live edge records and does not cache routes.
    """
    graph.vertex(current_vertex_id)
    finish = graph.vertex(finish_id)
    if finish.type not in {VertexType.FINISH, VertexType.START}:
        raise ValueError("finish_id must identify the finish or lap-boundary vertex")
    if len(set(remaining_checkpoint_ids)) != len(remaining_checkpoint_ids):
        raise ValueError("remaining checkpoints must be unique")
    checkpoint_orders: list[int] = []
    for checkpoint_id in remaining_checkpoint_ids:
        checkpoint = graph.vertex(checkpoint_id)
        if checkpoint.type is not VertexType.CHECKPOINT:
            raise ValueError("remaining checkpoint IDs must identify checkpoints")
        assert checkpoint.checkpoint_order is not None
        checkpoint_orders.append(checkpoint.checkpoint_order)
    if any(
        checkpoint_orders[index] >= checkpoint_orders[index + 1]
        for index in range(len(checkpoint_orders) - 1)
    ):
        raise ValueError("remaining checkpoints must be in checkpoint order")
    if algorithm not in {"dijkstra", "astar"}:
        raise ValueError("algorithm must be 'dijkstra' or 'astar'")

    targets = (*remaining_checkpoint_ids, finish_id)
    current = current_vertex_id
    legs: list[WeightedPathResult] = []
    full_path: list[int] = [current_vertex_id]
    all_edge_ids: list[int] = []
    counters = AlgorithmCounters()
    scalar_cost = 0.0
    distance = 0.0
    estimated_time = 0.0
    fuel = 0.0

    for target in targets:
        leg = (
            dijkstra(graph, current, target, cost_model, trace=trace)
            if algorithm == "dijkstra"
            else a_star(graph, current, target, cost_model, trace=trace)
        )
        legs.append(leg)
        counters.add(leg.counters)
        if not leg.found:
            progress = advance_checkpoint_progress(
                tuple(full_path), remaining_checkpoint_ids
            )
            return RoutePlan(
                algorithm=algorithm,
                found=False,
                path=tuple(full_path),
                edge_ids=tuple(all_edge_ids),
                legs=tuple(legs),
                credited_checkpoint_ids=progress.credited_checkpoint_ids,
                scalar_cost=float("inf"),
                distance=float("inf"),
                estimated_time=float("inf"),
                fuel=float("inf"),
                counters=counters.copy(),
                trace=trace_snapshot(trace),
            )
        full_path.extend(leg.path[1:])
        all_edge_ids.extend(leg.edge_ids)
        scalar_cost += leg.scalar_cost
        distance += leg.distance
        estimated_time += leg.estimated_time
        fuel += leg.fuel
        current = target

    progress = advance_checkpoint_progress(tuple(full_path), remaining_checkpoint_ids)
    return RoutePlan(
        algorithm=algorithm,
        found=True,
        path=tuple(full_path),
        edge_ids=tuple(all_edge_ids),
        legs=tuple(legs),
        credited_checkpoint_ids=progress.credited_checkpoint_ids,
        scalar_cost=scalar_cost,
        distance=distance,
        estimated_time=estimated_time,
        fuel=fuel,
        counters=counters.copy(),
        trace=trace_snapshot(trace),
    )
