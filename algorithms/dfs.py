"""DFS traversal, cycle/component/dead-end analysis, and bounded paths."""

from __future__ import annotations

from algorithms.common import (
    AlgorithmCounters,
    DFSAnalysisResult,
    TraceSink,
    TraceStep,
    trace_snapshot,
)
from models.graph import TrackGraph, VertexType


def analyze_dfs(
    graph: TrackGraph,
    start_id: int,
    finish_id: int | None = None,
    *,
    max_alternatives: int = 20,
    max_path_length: int | None = None,
    trace: TraceSink | None = None,
) -> DFSAnalysisResult:
    """Run deterministic DFS analyses.

    Traversal/cycle/components are ``O(V+E)`` time and ``O(V)`` space. Simple
    path enumeration is exponential in the worst case and is bounded by both
    ``max_alternatives`` and ``max_path_length`` (default ``|V|`` vertices).
    Components are weak components so mixed directed circuits are unambiguous.
    """
    graph.vertex(start_id)
    if finish_id is not None:
        graph.vertex(finish_id)
    if max_alternatives < 0:
        raise ValueError("max_alternatives must be non-negative")
    if max_path_length is None:
        max_path_length = max(1, graph.vertex_count)
    if max_path_length < 1:
        raise ValueError("max_path_length must be positive")

    counters = AlgorithmCounters()
    traversal = _traversal(graph, start_id, counters, trace)
    components = _weak_components(graph, counters)
    has_cycle = _has_cycle(graph, counters)
    dead_ends = () if finish_id is None else _dead_ends(
        graph, finish_id, counters
    )
    main_path: tuple[int, ...] = ()
    alternatives: tuple[tuple[int, ...], ...] = ()
    truncated = False
    if finish_id is not None:
        paths, truncated = _bounded_simple_paths(
            graph,
            start_id,
            finish_id,
            max_paths=max_alternatives + 1,
            max_path_length=max_path_length,
            counters=counters,
            trace=trace,
        )
        if paths:
            main_path = paths[0]
            alternatives = tuple(paths[1 : max_alternatives + 1])

    return DFSAnalysisResult(
        start_id=start_id,
        finish_id=finish_id,
        traversal=traversal,
        components=components,
        has_cycle=has_cycle,
        dead_ends=dead_ends,
        main_path=main_path,
        alternative_paths=alternatives,
        alternatives_truncated=truncated,
        counters=counters.copy(),
        trace=trace_snapshot(trace),
    )


def _traversal(
    graph: TrackGraph,
    start_id: int,
    counters: AlgorithmCounters,
    trace: TraceSink | None,
) -> tuple[int, ...]:
    visited: set[int] = set()
    order: list[int] = []
    stack = [start_id]
    counters.max_frontier = max(counters.max_frontier, 1)
    while stack:
        current = stack.pop()
        if current in visited:
            continue
        visited.add(current)
        order.append(current)
        counters.visited_vertices += 1
        counters.expanded_vertices += 1
        if trace is not None:
            trace.record(TraceStep("dfs", "visit", current, frontier=tuple(stack)))
        neighbors = graph.neighbors(current)
        for arc in neighbors:
            counters.examined_edges += 1
        for arc in reversed(neighbors):
            if arc.to_id not in visited:
                stack.append(arc.to_id)
        counters.max_frontier = max(counters.max_frontier, len(stack))
    return tuple(order)


def _weak_components(
    graph: TrackGraph,
    counters: AlgorithmCounters,
) -> tuple[tuple[int, ...], ...]:
    visited: set[int] = set()
    components: list[tuple[int, ...]] = []
    for root in graph.vertex_ids():
        if root in visited:
            continue
        stack = [root]
        component: list[int] = []
        visited.add(root)
        while stack:
            current = stack.pop()
            component.append(current)
            neighbors = graph.weak_neighbors(current)
            counters.examined_edges += len(neighbors)
            for neighbor in reversed(neighbors):
                if neighbor not in visited:
                    visited.add(neighbor)
                    stack.append(neighbor)
        components.append(tuple(component))
    return tuple(components)


def _has_cycle(graph: TrackGraph, counters: AlgorithmCounters) -> bool:
    color = {vertex_id: 0 for vertex_id in graph.vertex_ids()}

    def visit(vertex_id: int, parent_edge_id: int | None) -> bool:
        color[vertex_id] = 1
        for arc in graph.neighbors(vertex_id):
            counters.examined_edges += 1
            edge = graph.edge(arc.edge_id)
            if not edge.directed and arc.edge_id == parent_edge_id:
                continue
            if color[arc.to_id] == 1:
                return True
            if color[arc.to_id] == 0 and visit(arc.to_id, arc.edge_id):
                return True
        color[vertex_id] = 2
        return False

    for vertex_id in graph.vertex_ids():
        if color[vertex_id] == 0 and visit(vertex_id, None):
            return True
    return False


def _can_reach(
    graph: TrackGraph,
    source_id: int,
    target_id: int,
    counters: AlgorithmCounters,
) -> bool:
    stack = [source_id]
    visited = {source_id}
    while stack:
        current = stack.pop()
        if current == target_id:
            return True
        for arc in graph.neighbors(current):
            counters.examined_edges += 1
            if arc.to_id not in visited:
                visited.add(arc.to_id)
                stack.append(arc.to_id)
    return False


def _dead_ends(
    graph: TrackGraph,
    finish_id: int,
    counters: AlgorithmCounters,
) -> tuple[int, ...]:
    result: list[int] = []
    for vertex_id in graph.vertex_ids():
        vertex = graph.vertex(vertex_id)
        if vertex_id == finish_id or vertex.checkpoint_order is not None:
            continue
        outgoing = graph.neighbors(vertex_id)
        counters.examined_edges += len(outgoing)
        structural_dead_end = (
            vertex.type is VertexType.DEAD_END
            or not outgoing
            or (
                len(graph.incident_edge_ids(vertex_id)) <= 1
                and vertex.type not in {VertexType.START, VertexType.FINISH}
            )
        )
        if structural_dead_end or not _can_reach(
            graph, vertex_id, finish_id, counters
        ):
            result.append(vertex_id)
    return tuple(result)


def _bounded_simple_paths(
    graph: TrackGraph,
    start_id: int,
    finish_id: int,
    *,
    max_paths: int,
    max_path_length: int,
    counters: AlgorithmCounters,
    trace: TraceSink | None,
) -> tuple[list[tuple[int, ...]], bool]:
    if max_paths == 0:
        return [], False
    paths: list[tuple[int, ...]] = []
    path = [start_id]
    in_path = {start_id}
    truncated = False

    def visit(current: int) -> None:
        nonlocal truncated
        if len(paths) >= max_paths:
            truncated = True
            return
        if current == finish_id:
            paths.append(tuple(path))
            if trace is not None:
                trace.record(TraceStep("dfs", "path", current, frontier=tuple(path)))
            return
        if len(path) >= max_path_length:
            return
        for arc in graph.neighbors(current):
            counters.examined_edges += 1
            if arc.to_id in in_path:
                continue
            path.append(arc.to_id)
            in_path.add(arc.to_id)
            visit(arc.to_id)
            in_path.remove(arc.to_id)
            path.pop()
            if truncated:
                return

    visit(start_id)
    return paths, truncated

