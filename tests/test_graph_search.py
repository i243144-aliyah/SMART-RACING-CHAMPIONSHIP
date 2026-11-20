"""BFS, DFS, Dijkstra, A*, heap, trace, and independent-oracle tests."""

from __future__ import annotations

import pytest

from algorithms.bfs import bfs
from algorithms.common import TraceCollector
from algorithms.dfs import analyze_dfs
from algorithms.heap import BinaryMinHeap
from algorithms.shortest_paths import a_star, dijkstra
from models.graph import EdgeStatus, TrackGraph, Vertex, VertexType
from tests.graph_helpers import (
    add_distance_edge,
    add_vertices,
    distance_cost_model,
    exhaustive_simple_path_cost,
)


def test_manual_binary_heap_orders_keys_and_stable_ties() -> None:
    heap: BinaryMinHeap[str] = BinaryMinHeap()
    heap.push((2.0, 1), "later")
    heap.push((1.0, 5), "first")
    heap.push((2.0, 1), "stable-a")
    assert [heap.pop()[1], heap.pop()[1], heap.pop()[1]] == [
        "first",
        "later",
        "stable-a",
    ]


def test_bfs_minimum_edges_can_differ_from_dijkstra_cost() -> None:
    graph = TrackGraph()
    add_vertices(graph, 4)
    add_distance_edge(graph, 1, 0, 3, 10)
    add_distance_edge(graph, 2, 0, 1, 2)
    add_distance_edge(graph, 3, 1, 2, 2)
    add_distance_edge(graph, 4, 2, 3, 2)

    bfs_result = bfs(graph, 0, 3)
    weighted_result = dijkstra(graph, 0, 3, distance_cost_model())

    assert bfs_result.path == (0, 3)
    assert weighted_result.path == (0, 1, 2, 3)
    assert weighted_result.scalar_cost == 6
    assert weighted_result.distance == 6
    assert weighted_result.estimated_time == 6
    assert weighted_result.fuel == 6
    assert weighted_result.counters.heap_operations > 0


def test_source_target_unreachable_directed_and_blocked_cases() -> None:
    graph = TrackGraph()
    add_vertices(graph, 3)
    add_distance_edge(graph, 1, 0, 1, 1, directed=True)
    add_distance_edge(graph, 2, 1, 2, 1, directed=True)

    assert bfs(graph, 0, 0).path == (0,)
    assert dijkstra(graph, 0, 0, distance_cost_model()).scalar_cost == 0
    assert bfs(graph, 2, 0).found is False
    assert dijkstra(graph, 2, 0, distance_cost_model()).found is False
    graph.set_edge_status(2, EdgeStatus.BLOCKED)
    assert dijkstra(graph, 0, 2, distance_cost_model()).found is False


def test_equal_and_zero_cost_paths_are_deterministic() -> None:
    graph = TrackGraph()
    add_vertices(graph, 4)
    add_distance_edge(graph, 1, 0, 1, 0, directed=True)
    add_distance_edge(graph, 2, 1, 3, 1, directed=True)
    add_distance_edge(graph, 3, 0, 2, 0, directed=True)
    add_distance_edge(graph, 4, 2, 3, 1, directed=True)

    result = dijkstra(graph, 0, 3, distance_cost_model())
    assert result.path == (0, 1, 3)
    assert result.scalar_cost == 1


def test_dijkstra_and_astar_match_exhaustive_small_graph_oracle() -> None:
    graph = TrackGraph()
    add_vertices(graph, 6)
    for edge_id, start, end, cost in (
        (1, 0, 1, 3),
        (2, 0, 2, 1),
        (3, 2, 1, 1),
        (4, 1, 3, 2),
        (5, 2, 4, 2),
        (6, 4, 3, 1),
        (7, 3, 5, 2),
        (8, 4, 5, 8),
    ):
        add_distance_edge(graph, edge_id, start, end, cost, directed=True)
    model = distance_cost_model()
    oracle = exhaustive_simple_path_cost(graph, 0, 5, model)

    dijkstra_result = dijkstra(graph, 0, 5, model)
    trace = TraceCollector()
    astar_result = a_star(graph, 0, 5, model, trace=trace)

    assert oracle == 6
    assert dijkstra_result.scalar_cost == oracle
    assert astar_result.scalar_cost == oracle
    # Both routes through vertices 1 and 4 cost 6; lower vertex ID wins the tie.
    assert dijkstra_result.path == (0, 2, 1, 3, 5)
    assert astar_result.path == dijkstra_result.path
    assert astar_result.trace == tuple(trace.steps)
    assert any(step.action == "relax" for step in astar_result.trace)


def test_long_route_reconstructs_without_recursion() -> None:
    graph = TrackGraph()
    add_vertices(graph, 100)
    for vertex_id in range(99):
        add_distance_edge(
            graph,
            vertex_id,
            vertex_id,
            vertex_id + 1,
            1,
            directed=True,
        )

    result = dijkstra(graph, 0, 99, distance_cost_model())

    assert result.path == tuple(range(100))
    assert result.scalar_cost == 99


def test_astar_reopens_for_admissible_inconsistent_custom_heuristic() -> None:
    graph = TrackGraph()
    add_vertices(graph, 4)
    add_distance_edge(graph, 1, 0, 1, 2, directed=True)
    add_distance_edge(graph, 2, 0, 2, 1, directed=True)
    add_distance_edge(graph, 3, 2, 1, 0.5, directed=True)
    add_distance_edge(graph, 4, 1, 3, 2, directed=True)
    add_distance_edge(graph, 5, 2, 3, 100, directed=True)
    heuristic_values = {0: 3.5, 1: 0.0, 2: 2.5, 3: 0.0}

    result = a_star(
        graph,
        0,
        3,
        distance_cost_model(),
        heuristic=heuristic_values.__getitem__,
    )

    assert result.path == (0, 2, 1, 3)
    assert result.scalar_cost == 3.5
    assert result.counters.reopened_vertices == 1


def test_dfs_cycle_components_dead_ends_and_bounded_alternatives() -> None:
    graph = TrackGraph()
    for vertex_id, vertex_type in (
        (0, VertexType.START),
        (1, VertexType.INTERSECTION),
        (2, VertexType.FINISH),
        (3, VertexType.DEAD_END),
        (4, VertexType.INTERSECTION),
    ):
        graph.add_vertex(Vertex(vertex_id, vertex_id, 0, vertex_type))
    add_distance_edge(graph, 1, 0, 1, 1)
    add_distance_edge(graph, 2, 1, 2, 1)
    add_distance_edge(graph, 3, 2, 0, 1)
    add_distance_edge(graph, 4, 1, 3, 1)

    result = analyze_dfs(graph, 0, 2, max_alternatives=1)

    assert result.traversal == (0, 1, 2, 3)
    assert {frozenset(component) for component in result.components} == {
        frozenset({0, 1, 2, 3}),
        frozenset({4}),
    }
    assert result.has_cycle is True
    assert set(result.dead_ends) == {3, 4}
    assert result.main_path == (0, 1, 2)
    assert result.alternative_paths == ((0, 2),)


def test_optional_trace_and_counters_are_returned() -> None:
    graph = TrackGraph()
    add_vertices(graph, 2)
    add_distance_edge(graph, 1, 0, 1, 1)
    trace = TraceCollector()

    result = bfs(graph, 0, 1, trace=trace)

    assert result.trace == tuple(trace.steps)
    assert result.counters.visited_vertices == 2
    assert result.counters.examined_edges == 2
    assert {step.action for step in result.trace} >= {"discover", "expand"}


def test_dfs_examined_edges_cover_all_analysis_passes() -> None:
    graph = TrackGraph()
    add_vertices(graph, 2)
    add_distance_edge(graph, 1, 0, 1, 1)

    result = analyze_dfs(graph, 0)

    # Traversal, weak-component analysis, and cycle analysis each inspect the
    # two undirected arcs for this graph.
    assert result.counters.examined_edges == 6

