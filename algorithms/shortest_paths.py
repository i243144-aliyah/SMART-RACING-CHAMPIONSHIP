"""Dijkstra and A* over the shared non-negative scalar edge cost."""

from __future__ import annotations

from math import isfinite
from typing import Callable

from algorithms.common import (
    AlgorithmCounters,
    TraceSink,
    TraceStep,
    WeightedPathResult,
    trace_snapshot,
)
from algorithms.heap import BinaryMinHeap
from models.costs import CostModel
from models.graph import TrackGraph


Heuristic = Callable[[int], float]


def dijkstra(
    graph: TrackGraph,
    source_id: int,
    target_id: int,
    cost_model: CostModel,
    *,
    trace: TraceSink | None = None,
) -> WeightedPathResult:
    """Return an optimal path for the shared non-negative scalar cost.

    With the custom binary heap, time is ``O((V+E) log V)`` in the standard
    sparse simple-graph model (duplicate stale entries are skipped). Auxiliary
    space is ``O(V+E)`` in the worst case because stale heap entries are retained
    until popped.
    """
    return _best_first_search(
        "dijkstra",
        graph,
        source_id,
        target_id,
        cost_model,
        heuristic=lambda _vertex_id: 0.0,
        trace=trace,
        reopen_closed=False,
    )


def a_star(
    graph: TrackGraph,
    source_id: int,
    target_id: int,
    cost_model: CostModel,
    *,
    heuristic: Heuristic | None = None,
    trace: TraceSink | None = None,
) -> WeightedPathResult:
    """Return an optimal path when ``heuristic`` is admissible.

    The default heuristic is the cost model's proven consistent Euclidean lower
    bound, falling back to zero whenever its proof preconditions fail. Closed
    vertices are reopened on a better ``g`` value, so admissible but inconsistent
    custom heuristics are supported too. Callers are responsible for the
    admissibility of a custom heuristic.
    """
    selected_heuristic = heuristic or cost_model.consistent_euclidean_heuristic(
        graph, target_id
    )
    return _best_first_search(
        "astar",
        graph,
        source_id,
        target_id,
        cost_model,
        heuristic=selected_heuristic,
        trace=trace,
        reopen_closed=True,
    )


def _best_first_search(
    algorithm: str,
    graph: TrackGraph,
    source_id: int,
    target_id: int,
    cost_model: CostModel,
    *,
    heuristic: Heuristic,
    trace: TraceSink | None,
    reopen_closed: bool,
) -> WeightedPathResult:
    graph.vertex(source_id)
    graph.vertex(target_id)
    source_h = _validated_heuristic(heuristic, source_id)
    target_h = _validated_heuristic(heuristic, target_id)
    if abs(target_h) > 1e-12:
        raise ValueError("heuristic must be zero at the target")

    distances: dict[int, float] = {source_id: 0.0}
    parents: dict[int, tuple[int, int]] = {}
    discovered = {source_id}
    closed: set[int] = set()
    heap: BinaryMinHeap[tuple[int, float]] = BinaryMinHeap()
    heap.push((source_h, source_id), (source_id, 0.0))
    counters = AlgorithmCounters(
        visited_vertices=1, heap_pushes=1, max_frontier=1
    )

    while heap:
        (_priority, _tie), (current, queued_g) = heap.pop()
        counters.heap_pops += 1
        if queued_g > distances.get(current, float("inf")) + 1e-12:
            continue
        if current in closed:
            continue
        closed.add(current)
        counters.expanded_vertices += 1
        if trace is not None:
            trace.record(
                TraceStep(
                    algorithm,
                    "expand",
                    current,
                    value=distances[current],
                )
            )
        if current == target_id:
            break

        for arc in graph.neighbors(current):
            counters.examined_edges += 1
            edge = graph.edge(arc.edge_id)
            edge_cost = cost_model.edge_cost(edge)
            if edge_cost < 0 or not isfinite(edge_cost):
                raise ValueError("route edge costs must be finite and non-negative")
            candidate = distances[current] + edge_cost
            old = distances.get(arc.to_id, float("inf"))
            if candidate + 1e-12 >= old:
                continue
            if arc.to_id in closed:
                if not reopen_closed:
                    continue
                closed.remove(arc.to_id)
                counters.reopened_vertices += 1
            distances[arc.to_id] = candidate
            parents[arc.to_id] = (current, arc.edge_id)
            counters.relaxed_edges += 1
            if arc.to_id not in discovered:
                discovered.add(arc.to_id)
                counters.visited_vertices += 1
            estimate = candidate + _validated_heuristic(heuristic, arc.to_id)
            heap.push((estimate, arc.to_id), (arc.to_id, candidate))
            counters.heap_pushes += 1
            counters.max_frontier = max(counters.max_frontier, len(heap))
            if trace is not None:
                trace.record(
                    TraceStep(
                        algorithm,
                        "relax",
                        current,
                        arc.to_id,
                        arc.edge_id,
                        value=candidate,
                    )
                )

    if target_id not in distances or target_id not in closed:
        return _unreachable_result(
            algorithm, source_id, target_id, counters, trace
        )
    path, edge_ids = _reconstruct_weighted_path(
        parents, source_id, target_id
    )
    return _build_result(
        algorithm,
        graph,
        source_id,
        target_id,
        path,
        edge_ids,
        distances[target_id],
        cost_model,
        counters,
        trace,
    )


def _validated_heuristic(heuristic: Heuristic, vertex_id: int) -> float:
    value = float(heuristic(vertex_id))
    if not isfinite(value) or value < 0:
        raise ValueError("heuristic values must be finite and non-negative")
    return value


def _reconstruct_weighted_path(
    parents: dict[int, tuple[int, int]], source_id: int, target_id: int
) -> tuple[tuple[int, ...], tuple[int, ...]]:
    if source_id == target_id:
        return (source_id,), ()
    vertices = [target_id]
    edges: list[int] = []
    current = target_id
    while current != source_id:
        parent, edge_id = parents[current]
        vertices.append(parent)
        edges.append(edge_id)
        current = parent
    vertices.reverse()
    edges.reverse()
    return tuple(vertices), tuple(edges)


def _build_result(
    algorithm: str,
    graph: TrackGraph,
    source_id: int,
    target_id: int,
    path: tuple[int, ...],
    edge_ids: tuple[int, ...],
    scalar_cost: float,
    cost_model: CostModel,
    counters: AlgorithmCounters,
    trace: TraceSink | None,
) -> WeightedPathResult:
    distance = 0.0
    estimated_time = 0.0
    fuel = 0.0
    for edge_id in edge_ids:
        metrics = cost_model.effective_metrics(graph.edge(edge_id))
        distance += metrics.distance
        estimated_time += metrics.time
        fuel += metrics.fuel
    return WeightedPathResult(
        algorithm=algorithm,
        source_id=source_id,
        target_id=target_id,
        found=True,
        path=path,
        edge_ids=edge_ids,
        scalar_cost=scalar_cost,
        distance=distance,
        estimated_time=estimated_time,
        fuel=fuel,
        counters=counters.copy(),
        trace=trace_snapshot(trace),
    )


def _unreachable_result(
    algorithm: str,
    source_id: int,
    target_id: int,
    counters: AlgorithmCounters,
    trace: TraceSink | None,
) -> WeightedPathResult:
    return WeightedPathResult(
        algorithm=algorithm,
        source_id=source_id,
        target_id=target_id,
        found=False,
        path=(),
        edge_ids=(),
        scalar_cost=float("inf"),
        distance=float("inf"),
        estimated_time=float("inf"),
        fuel=float("inf"),
        counters=counters.copy(),
        trace=trace_snapshot(trace),
    )
