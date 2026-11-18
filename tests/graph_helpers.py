"""Small explicit graph builders and independent test oracles."""

from __future__ import annotations

from models.costs import CostModel, CostReferences, CostWeights
from models.graph import Edge, TrackGraph, Vertex, VertexType


def distance_cost_model() -> CostModel:
    return CostModel(
        weights=CostWeights(1.0, 0.0, 0.0, 0.0, 0.0),
        references=CostReferences(1.0, 1.0, 1.0, 1.0, 1.0),
    )


def add_vertices(graph: TrackGraph, count: int) -> None:
    for vertex_id in range(count):
        graph.add_vertex(
            Vertex(vertex_id, float(vertex_id), 0.0, VertexType.INTERSECTION)
        )


def exhaustive_simple_path_cost(
    graph: TrackGraph, source_id: int, target_id: int, cost_model: CostModel
) -> float:
    """Independent exhaustive oracle for intentionally tiny test graphs."""
    best = float("inf")
    visited = {source_id}

    def visit(current: int, cost: float) -> None:
        nonlocal best
        if current == target_id:
            best = min(best, cost)
            return
        for arc in graph.neighbors(current):
            if arc.to_id in visited:
                continue
            visited.add(arc.to_id)
            visit(arc.to_id, cost + cost_model.edge_cost(graph.edge(arc.edge_id)))
            visited.remove(arc.to_id)

    visit(source_id, 0.0)
    return best


def add_distance_edge(
    graph: TrackGraph,
    edge_id: int,
    from_id: int,
    to_id: int,
    distance: float,
    *,
    directed: bool = False,
) -> None:
    graph.add_edge(
        Edge(
            edge_id,
            from_id,
            to_id,
            distance=distance,
            base_time=distance,
            fuel_cost=distance,
            difficulty=1,
            directed=directed,
        )
    )

