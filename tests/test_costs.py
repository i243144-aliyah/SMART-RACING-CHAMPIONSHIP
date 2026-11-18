"""Normalized scalar cost and route-preset tests."""

from __future__ import annotations

import pytest

from algorithms.shortest_paths import dijkstra
from models.costs import CostModel, CostPreset, CostReferences, CostWeights
from models.graph import Edge, EdgeStatus, TrackGraph, Vertex, VertexType


def test_effective_metrics_preserve_units_and_restricted_time() -> None:
    model = CostModel(
        weights=CostWeights(1, 1, 1, 1, 1),
        references=CostReferences(10, 20, 30, 4, 5),
        restricted_time_multiplier=1.5,
    )
    edge = Edge(
        1,
        0,
        1,
        distance=5,
        base_time=10,
        fuel_cost=3,
        difficulty=3,
        status=EdgeStatus.RESTRICTED,
        obstacle_penalty=2,
    )
    metrics = model.effective_metrics(edge)

    assert metrics.distance == 5
    assert metrics.time == 15
    assert metrics.fuel == pytest.approx(3.6)
    assert metrics.difficulty_penalty == 2
    assert metrics.obstacle_penalty == 2
    assert model.edge_cost(edge) == pytest.approx(0.5 + 0.75 + 0.12 + 0.5 + 0.4)


def test_blocked_cost_and_invalid_normalization_are_rejected() -> None:
    with pytest.raises(ValueError, match="positive finite"):
        CostReferences(distance=0)
    with pytest.raises(ValueError, match="non-negative"):
        CostWeights(-1, 0, 0, 0, 0)
    blocked = Edge(1, 0, 1, 1, 1, 1, 1, status=EdgeStatus.BLOCKED)
    with pytest.raises(ValueError, match="not traversable"):
        CostModel().edge_cost(blocked)


def test_speed_and_economy_presets_choose_different_routes() -> None:
    graph = TrackGraph()
    for vertex_id in range(4):
        graph.add_vertex(Vertex(vertex_id, vertex_id, 0, VertexType.INTERSECTION))
    # Route 0-1-3: short and economical, but slow.
    graph.add_edge(Edge(1, 0, 1, 1, 9, 1, 1))
    graph.add_edge(Edge(2, 1, 3, 1, 9, 1, 1))
    # Route 0-2-3: longer and fuel-heavy, but fast.
    graph.add_edge(Edge(3, 0, 2, 4, 1, 4, 1))
    graph.add_edge(Edge(4, 2, 3, 4, 1, 4, 1))
    references = CostReferences(10, 10, 10, 4, 5)

    speed = dijkstra(
        graph, 0, 3, CostModel.from_preset(CostPreset.SPEED, references=references)
    )
    economy = dijkstra(
        graph, 0, 3, CostModel.from_preset(CostPreset.ECONOMY, references=references)
    )

    assert speed.path == (0, 2, 3)
    assert economy.path == (0, 1, 3)
    for preset in CostPreset:
        weights = preset.weights
        assert (
            weights.distance
            + weights.time
            + weights.fuel
            + weights.difficulty
            + weights.obstacle
        ) == pytest.approx(1.0)

