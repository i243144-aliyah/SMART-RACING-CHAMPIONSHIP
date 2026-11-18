"""Validated graph models and dynamic topology-preserving updates."""

from __future__ import annotations

import pytest

from models.graph import Edge, EdgeStatus, TrackGraph, Vertex, VertexType


def test_vertex_and_edge_boundary_validation() -> None:
    with pytest.raises(ValueError, match="positive checkpoint_order"):
        Vertex(1, 0, 0, VertexType.CHECKPOINT)
    with pytest.raises(ValueError, match="only checkpoint"):
        Vertex(1, 0, 0, VertexType.INTERSECTION, checkpoint_order=1)
    with pytest.raises(ValueError, match="difficulty"):
        Edge(1, 0, 1, 1, 1, 1, 6)
    with pytest.raises(ValueError, match="non-negative"):
        Edge(1, 0, 1, -1, 1, 1, 1)


def test_duplicate_ids_and_missing_endpoints_are_rejected() -> None:
    graph = TrackGraph()
    graph.add_vertex(Vertex(0, 0, 0, VertexType.START))
    with pytest.raises(ValueError, match="duplicate vertex"):
        graph.add_vertex(Vertex(0, 1, 1, VertexType.FINISH))
    with pytest.raises(ValueError, match="endpoints"):
        graph.add_edge(Edge(0, 0, 99, 1, 1, 1, 1))


def test_directed_and_undirected_adjacency() -> None:
    graph = TrackGraph()
    for vertex_id in range(3):
        graph.add_vertex(Vertex(vertex_id, vertex_id, 0, VertexType.INTERSECTION))
    graph.add_edge(Edge(10, 0, 1, 1, 1, 1, 1, directed=False))
    graph.add_edge(Edge(11, 1, 2, 1, 1, 1, 1, directed=True))

    assert [(arc.to_id, arc.edge_id) for arc in graph.neighbors(0)] == [(1, 10)]
    assert [(arc.to_id, arc.edge_id) for arc in graph.neighbors(1)] == [
        (0, 10),
        (2, 11),
    ]
    assert graph.neighbors(2) == ()


def test_dynamic_status_and_service_changes_do_not_rebuild_topology() -> None:
    graph = TrackGraph()
    graph.add_vertex(Vertex(0, 0, 0, VertexType.START))
    graph.add_vertex(Vertex(1, 1, 0, VertexType.FUEL_STATION))
    graph.add_edge(Edge(5, 0, 1, 1, 1, 1, 1))
    token = graph.topology_token
    counts = (graph.vertex_count, graph.edge_count)

    graph.set_edge_status(5, EdgeStatus.BLOCKED)
    assert graph.neighbors(0) == ()
    assert graph.neighbors(0, include_blocked=True)[0].edge_id == 5
    graph.set_edge_status(5, EdgeStatus.RESTRICTED)
    assert graph.neighbors(0)[0].edge_id == 5
    graph.set_service_active(1, False)

    assert graph.vertex(1).active is False
    assert graph.topology_token == token
    assert (graph.vertex_count, graph.edge_count) == counts
    with pytest.raises(ValueError, match="only fuel stations"):
        graph.set_service_active(0, False)


def test_checkpoint_order_is_unique_when_requested() -> None:
    graph = TrackGraph()
    graph.add_vertex(Vertex(1, 0, 0, VertexType.CHECKPOINT, 1))
    graph.add_vertex(Vertex(2, 1, 0, VertexType.CHECKPOINT, 1))
    with pytest.raises(ValueError, match="duplicate checkpoint order"):
        graph.checkpoints()

