"""Kruskal, backtracking, predefined circuits, and validator tests."""

from __future__ import annotations

import subprocess
import sys
from dataclasses import replace
from itertools import combinations
from unittest.mock import patch

from algorithms.mst import CandidateRoad, kruskal_mst
from data.tracks import load_predefined_circuits
from data.tracks.predefined import PREDEFINED_TEMPLATES
from generation.backtracking import (
    PlacementRequest,
    SpacingRule,
    place_roles,
    place_roles_with_retries,
)
from generation.builder import build_predefined_circuit
from generation.validator import CircuitValidationReport, validate_circuit
from models.circuit import Circuit
from models.events import EventType
from models.graph import Edge, TrackGraph, Vertex, VertexType


def test_generation_and_track_packages_import_in_either_order() -> None:
    for statement in (
        "import generation; import data.tracks",
        "import data.tracks; import generation",
    ):
        result = subprocess.run(
            [sys.executable, "-c", statement],
            check=False,
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0, result.stderr


def _independent_spanning_tree_minimum(
    vertex_ids: tuple[int, ...], roads: tuple[CandidateRoad, ...]
) -> float:
    best = float("inf")
    for selected in combinations(roads, len(vertex_ids) - 1):
        adjacency = {vertex_id: set() for vertex_id in vertex_ids}
        for road in selected:
            adjacency[road.from_id].add(road.to_id)
            adjacency[road.to_id].add(road.from_id)
        stack = [vertex_ids[0]]
        visited = {vertex_ids[0]}
        while stack:
            current = stack.pop()
            for neighbor in adjacency[current]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    stack.append(neighbor)
        if len(visited) == len(vertex_ids):
            best = min(best, sum(road.weight for road in selected))
    return best


def test_kruskal_matches_independent_small_graph_property_oracle() -> None:
    vertices = (0, 1, 2, 3)
    roads = (
        CandidateRoad(0, 0, 1, 1),
        CandidateRoad(1, 1, 2, 2),
        CandidateRoad(2, 2, 3, 1),
        CandidateRoad(3, 0, 3, 10),
        CandidateRoad(4, 0, 2, 4),
    )
    result = kruskal_mst(vertices, roads)

    assert result.connected is True
    assert len(result.edges) == len(vertices) - 1
    assert result.total_weight == _independent_spanning_tree_minimum(vertices, roads) == 4


def test_disconnected_kruskal_result_is_explicit_forest() -> None:
    result = kruskal_mst(
        (0, 1, 2, 3),
        (CandidateRoad(0, 0, 1, 1), CandidateRoad(1, 2, 3, 1)),
    )
    assert result.connected is False
    assert result.component_count == 2
    assert len(result.edges) == 2


def _placement_graph() -> TrackGraph:
    graph = TrackGraph()
    for vertex_id in range(4):
        graph.add_vertex(Vertex(vertex_id, vertex_id, 0, VertexType.INTERSECTION))
    for edge_id in range(3):
        graph.add_edge(Edge(edge_id, edge_id, edge_id + 1, 1, 1, 1, 1))
    return graph


def test_backtracking_is_seeded_deterministic_and_obeys_spacing() -> None:
    graph = _placement_graph()
    requests = (
        PlacementRequest("fuel_a", VertexType.FUEL_STATION, (0, 1, 2, 3)),
        PlacementRequest("fuel_b", VertexType.FUEL_STATION, (0, 1, 2, 3)),
    )
    first = place_roles(
        graph,
        requests,
        spacing_rules=(SpacingRule(VertexType.FUEL_STATION, 3),),
        seed=42,
    )
    second = place_roles(
        graph,
        requests,
        spacing_rules=(SpacingRule(VertexType.FUEL_STATION, 3),),
        seed=42,
    )

    assert first.success is True
    assert first.assignments == second.assignments
    assert {assignment.vertex_id for assignment in first.assignments} == {0, 3}
    assert first.pruned_branches > 0


def test_backtracking_failure_pruning_and_bounded_retries() -> None:
    graph = _placement_graph()
    impossible = (
        PlacementRequest("one", VertexType.FUEL_STATION, (0,)),
        PlacementRequest("two", VertexType.NITRO_PICKUP, (0,)),
    )
    result = place_roles_with_retries(
        graph,
        impossible,
        base_seed=7,
        max_retries=3,
        max_nodes_per_attempt=10,
    )

    assert result.success is False
    assert result.attempts == 3
    assert result.pruned_branches > 0
    assert "unsatisfiable" in (result.failure_reason or "")


def test_backtracking_never_exceeds_node_bound() -> None:
    result = place_roles(
        _placement_graph(),
        (
            PlacementRequest(
                "impossible",
                VertexType.FUEL_STATION,
                (0, 1),
                min_degree=3,
            ),
        ),
        seed=1,
        max_nodes=1,
    )

    assert result.success is False
    assert result.explored_nodes == 1
    assert result.failure_reason == "node limit reached"


def test_all_three_predefined_circuits_validate_and_are_distinct() -> None:
    circuits = load_predefined_circuits()
    assert len(circuits) == 3
    signatures = set()
    for circuit in circuits:
        report = validate_circuit(circuit)
        assert report.valid, report.errors
        assert report.checkpoint_count >= 10
        assert report.shortcut_count >= 2
        assert report.alternative_path_count >= 1
        assert report.fuel_plan_cost is not None
        assert report.fuel_plan_cost <= 100
        assert len(circuit.mst_edge_ids) == circuit.graph.vertex_count - 1
        assert circuit.placement_attempts <= 100
        signatures.add(
            frozenset(
                (edge.from_id, edge.to_id, edge.directed, edge.is_shortcut)
                for edge in circuit.graph.edges()
            )
        )
    assert len(signatures) == 3


def test_predefined_construction_is_deterministic() -> None:
    first = build_predefined_circuit(PREDEFINED_TEMPLATES[0])
    second = build_predefined_circuit(PREDEFINED_TEMPLATES[0])
    first_roles = tuple(
        (vertex.id, vertex.type, vertex.checkpoint_order, vertex.active)
        for vertex in first.graph.vertices()
    )
    second_roles = tuple(
        (vertex.id, vertex.type, vertex.checkpoint_order, vertex.active)
        for vertex in second.graph.vertices()
    )
    assert first_roles == second_roles
    assert first.mst_edge_ids == second.mst_edge_ids
    assert first.initial_events == second.initial_events


def test_predefined_obstacles_are_backtracked_onto_non_mst_roads() -> None:
    with patch(
        "generation.builder.place_roles_with_retries",
        wraps=place_roles_with_retries,
    ) as placement:
        circuit = build_predefined_circuit(PREDEFINED_TEMPLATES[0])

    requests = placement.call_args.args[1]
    assert any(request.key == "obstacle" for request in requests)
    obstacle_ids = tuple(
        edge.id for edge in circuit.graph.edges() if edge.obstacle_penalty > 0
    )
    assert obstacle_ids
    assert all(edge_id not in circuit.mst_edge_ids for edge_id in obstacle_ids)


def test_builder_retries_after_validator_rejection() -> None:
    original_validate = validate_circuit
    calls = 0

    def reject_once(circuit: Circuit) -> CircuitValidationReport:
        nonlocal calls
        calls += 1
        if calls == 1:
            return CircuitValidationReport(
                False, ("forced first-candidate rejection",), 0, 0, 0, None
            )
        return original_validate(circuit)

    with patch("generation.validator.validate_circuit", side_effect=reject_once):
        circuit = build_predefined_circuit(PREDEFINED_TEMPLATES[0], max_retries=3)

    assert calls == 2
    assert circuit.placement_attempts == 2
    assert circuit.construction_seed == PREDEFINED_TEMPLATES[0].seed + 1


def test_validator_reports_invalid_road_event_target_without_raising() -> None:
    circuit = load_predefined_circuits()[0]
    events = tuple(
        replace(event, target_id=9999)
        if event.type is EventType.ROAD_BLOCKAGE
        else event
        for event in circuit.initial_events
    )
    invalid = replace(circuit, initial_events=events)

    report = validate_circuit(invalid)

    assert report.valid is False
    assert any("does not exist" in error for error in report.errors)


def test_validator_rejects_fixed_detour_that_uses_the_blocked_edge() -> None:
    circuit = load_predefined_circuits()[0]
    invalid = replace(
        circuit,
        opponent_fixed_detour=circuit.opponent_return_route,
    )

    report = validate_circuit(invalid)

    assert report.valid is False
    assert any("fixed detour" in error for error in report.errors)


def test_validator_rejects_circuit_without_modeled_obstacle() -> None:
    circuit = load_predefined_circuits()[0]
    graph = TrackGraph()
    for vertex in circuit.graph.vertices():
        graph.add_vertex(vertex)
    for edge in circuit.graph.edges():
        graph.add_edge(replace(edge, obstacle_penalty=0.0))
    invalid = replace(circuit, graph=graph)

    report = validate_circuit(invalid)

    assert report.valid is False
    assert any("modeled obstacle" in error for error in report.errors)


def test_validator_rejects_invalid_candidate() -> None:
    graph = TrackGraph()
    graph.add_vertex(Vertex(0, 0, 0, VertexType.START))
    graph.add_vertex(Vertex(1, 1, 0, VertexType.FINISH))
    graph.add_edge(Edge(0, 0, 1, 1, 1, 1, 1))
    invalid = Circuit("Invalid", graph, 0, 1, (), (0,), 1, 1)

    report = validate_circuit(invalid)

    assert report.valid is False
    assert any("10 mandatory checkpoints" in error for error in report.errors)
    assert any("2 shortcuts" in error for error in report.errors)

