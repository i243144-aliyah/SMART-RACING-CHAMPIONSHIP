"""Checkpoint progress and graph-change replanning tests."""

from __future__ import annotations

import pytest

from engine.checkpoints import advance_checkpoint_progress
from engine.routing import plan_checkpoint_route
from models.graph import EdgeStatus, TrackGraph, Vertex, VertexType
from tests.graph_helpers import add_distance_edge, distance_cost_model


def test_later_checkpoint_pass_is_not_credited_out_of_order() -> None:
    progress = advance_checkpoint_progress((0, 2, 1), (1, 2))
    assert progress.credited_checkpoint_ids == (1,)
    assert progress.next_index == 1


def test_checkpoint_route_revisits_later_checkpoint_for_credit() -> None:
    graph = TrackGraph()
    graph.add_vertex(Vertex(0, 0, 0, VertexType.START))
    graph.add_vertex(Vertex(1, 2, 0, VertexType.CHECKPOINT, 1))
    graph.add_vertex(Vertex(2, 1, 0, VertexType.CHECKPOINT, 2))
    graph.add_vertex(Vertex(3, 3, 0, VertexType.FINISH))
    add_distance_edge(graph, 1, 0, 2, 1, directed=True)
    add_distance_edge(graph, 2, 2, 1, 1, directed=True)
    add_distance_edge(graph, 3, 1, 2, 1, directed=True)
    add_distance_edge(graph, 4, 2, 3, 1, directed=True)

    plan = plan_checkpoint_route(
        graph, 0, (1, 2), 3, distance_cost_model(), algorithm="astar"
    )

    assert plan.found is True
    assert plan.path == (0, 2, 1, 2, 3)
    assert plan.credited_checkpoint_ids == (1, 2)
    assert [leg.target_id for leg in plan.legs] == [1, 2, 3]
    assert plan.scalar_cost == 4


def test_replanning_reads_live_blocked_and_restricted_edges() -> None:
    graph = TrackGraph()
    graph.add_vertex(Vertex(0, 0, 0, VertexType.START))
    graph.add_vertex(Vertex(1, 1, 0, VertexType.INTERSECTION))
    graph.add_vertex(Vertex(2, 0, 1, VertexType.INTERSECTION))
    graph.add_vertex(Vertex(3, 2, 0, VertexType.CHECKPOINT, 1))
    graph.add_vertex(Vertex(4, 3, 0, VertexType.FINISH))
    add_distance_edge(graph, 1, 0, 1, 1)
    add_distance_edge(graph, 2, 1, 3, 1)
    add_distance_edge(graph, 3, 0, 2, 2)
    add_distance_edge(graph, 4, 2, 3, 2)
    add_distance_edge(graph, 5, 3, 4, 1)
    model = distance_cost_model()

    initial = plan_checkpoint_route(graph, 0, (3,), 4, model)
    graph.set_edge_status(2, EdgeStatus.BLOCKED)
    after_block = plan_checkpoint_route(graph, 0, (3,), 4, model)
    graph.set_edge_status(2, EdgeStatus.RESTRICTED)
    after_restore = plan_checkpoint_route(graph, 0, (3,), 4, model)

    assert initial.path == (0, 1, 3, 4)
    assert after_block.path == (0, 2, 3, 4)
    assert after_restore.path == initial.path
    assert after_block.scalar_cost > initial.scalar_cost


def test_unreachable_checkpoint_returns_explicit_failed_plan() -> None:
    graph = TrackGraph()
    graph.add_vertex(Vertex(0, 0, 0, VertexType.START))
    graph.add_vertex(Vertex(1, 1, 0, VertexType.CHECKPOINT, 1))
    graph.add_vertex(Vertex(2, 2, 0, VertexType.FINISH))

    result = plan_checkpoint_route(graph, 0, (1,), 2, distance_cost_model())

    assert result.found is False
    assert result.scalar_cost == float("inf")
    assert result.legs[0].found is False


def test_route_planner_rejects_out_of_order_checkpoint_input() -> None:
    graph = TrackGraph()
    graph.add_vertex(Vertex(0, 0, 0, VertexType.START))
    graph.add_vertex(Vertex(1, 1, 0, VertexType.CHECKPOINT, 1))
    graph.add_vertex(Vertex(2, 2, 0, VertexType.CHECKPOINT, 2))
    graph.add_vertex(Vertex(3, 3, 0, VertexType.FINISH))

    with pytest.raises(ValueError, match="checkpoint order"):
        plan_checkpoint_route(graph, 0, (2, 1), 3, distance_cost_model())
