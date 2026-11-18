"""Breadth-first reachability and minimum-edge path search."""

from __future__ import annotations

from collections import deque

from algorithms.common import (
    AlgorithmCounters,
    TraceSink,
    TraceStep,
    UnweightedSearchResult,
    trace_snapshot,
)
from models.graph import TrackGraph


def _reconstruct_path(
    parents: dict[int, int | None], source_id: int, target_id: int
) -> tuple[int, ...]:
    if target_id not in parents:
        return ()
    path = [target_id]
    while path[-1] != source_id:
        parent = parents[path[-1]]
        if parent is None:
            return ()
        path.append(parent)
    path.reverse()
    return tuple(path)


def bfs(
    graph: TrackGraph,
    source_id: int,
    target_id: int | None = None,
    *,
    trace: TraceSink | None = None,
) -> UnweightedSearchResult:
    """Explore all reachable vertices and optionally return a minimum-edge path.

    Time is ``O(V+E)`` and auxiliary space is ``O(V)`` over the reachable
    subgraph. Blocked edges are absent; restricted edges remain traversable.
    """
    graph.vertex(source_id)
    if target_id is not None:
        graph.vertex(target_id)

    queue: deque[int] = deque([source_id])
    parents: dict[int, int | None] = {source_id: None}
    discovery_order: list[int] = [source_id]
    counters = AlgorithmCounters(visited_vertices=1, max_frontier=1)
    if trace is not None:
        trace.record(TraceStep("bfs", "discover", source_id, frontier=(source_id,)))

    while queue:
        current = queue.popleft()
        counters.expanded_vertices += 1
        if trace is not None:
            trace.record(TraceStep("bfs", "expand", current, frontier=tuple(queue)))
        for arc in graph.neighbors(current):
            counters.examined_edges += 1
            if arc.to_id in parents:
                continue
            parents[arc.to_id] = current
            discovery_order.append(arc.to_id)
            queue.append(arc.to_id)
            counters.visited_vertices += 1
            counters.max_frontier = max(counters.max_frontier, len(queue))
            if trace is not None:
                trace.record(
                    TraceStep(
                        "bfs",
                        "discover",
                        current,
                        arc.to_id,
                        arc.edge_id,
                        tuple(queue),
                    )
                )

    found = target_id is None or target_id in parents
    path = (
        ()
        if target_id is None or target_id not in parents
        else _reconstruct_path(parents, source_id, target_id)
    )
    return UnweightedSearchResult(
        source_id=source_id,
        target_id=target_id,
        found=found,
        path=path,
        reachable_vertices=tuple(discovery_order),
        counters=counters.copy(),
        trace=trace_snapshot(trace),
    )

