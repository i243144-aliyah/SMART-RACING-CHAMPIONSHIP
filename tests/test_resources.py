"""Fuel, nitro, station, and physically feasible recommendation tests."""

from __future__ import annotations

import pytest

from engine.resource_planner import (
    PickupBudget,
    PickupRequest,
    recommend_nitro_pickups,
    validate_refuel_decision,
)
from engine.resources import (
    calculate_edge_traversal,
    collect_nitro,
    refuel_at_station,
    simulate_route_resources,
)
from engine.routing import plan_checkpoint_route
from models.graph import Edge, TrackGraph, Vertex, VertexType
from models.resources import DEFAULT_RESOURCE_RULES, edge_fuel_required
from tests.graph_helpers import add_distance_edge, distance_cost_model


def test_section_43_defaults_and_difficulty_fuel_multiplier() -> None:
    rules = DEFAULT_RESOURCE_RULES
    edge = Edge(1, 0, 1, 1, 1, 10, difficulty=5)

    assert rules.fuel_capacity == 100
    assert rules.max_fuel_purchase == 40
    assert rules.nitro_capacity == 3
    assert rules.nitro_speed_multiplier == 1.5
    assert rules.nitro_duration == 4
    assert rules.nitro_fuel_multiplier == 2
    assert edge_fuel_required(edge) == pytest.approx(14)


def test_partial_edge_nitro_window_applies_only_to_affected_fraction() -> None:
    edge = Edge(1, 0, 1, 1, base_time=10, fuel_cost=10, difficulty=1)
    result = calculate_edge_traversal(edge, nitro_seconds_remaining=4)

    assert result.boosted_fraction == pytest.approx(0.6)
    assert result.actual_time == pytest.approx(8)
    assert result.fuel_used == pytest.approx(16)
    assert result.nitro_seconds_remaining == pytest.approx(0)


def test_nitro_window_carries_across_edges_then_expires_partway() -> None:
    graph = TrackGraph()
    for vertex_id in range(3):
        graph.add_vertex(Vertex(vertex_id, vertex_id, 0, VertexType.INTERSECTION))
    graph.add_edge(Edge(1, 0, 1, 1, base_time=3, fuel_cost=10, difficulty=1, directed=True))
    graph.add_edge(Edge(2, 1, 2, 1, base_time=10, fuel_cost=10, difficulty=1, directed=True))

    result = simulate_route_resources(
        graph,
        (1, 2),
        0,
        starting_fuel=100,
        starting_nitro_charges=1,
        nitro_activation_indices=(0,),
    )

    assert result.feasible is True
    assert result.total_time == pytest.approx(11)
    assert result.fuel_used == pytest.approx(33)
    assert result.traversals[0].boosted_fraction == pytest.approx(1)
    assert result.traversals[1].boosted_fraction == pytest.approx(0.3)
    assert result.remaining_nitro_charges == 0


def test_no_fuel_and_overlapping_nitro_activation_are_rejected() -> None:
    graph = TrackGraph()
    for vertex_id in range(3):
        graph.add_vertex(Vertex(vertex_id, vertex_id, 0, VertexType.INTERSECTION))
    add_distance_edge(graph, 1, 0, 1, 3, directed=True)
    add_distance_edge(graph, 2, 1, 2, 3, directed=True)

    no_fuel = simulate_route_resources(graph, (1,), 0, starting_fuel=0)
    overlap = simulate_route_resources(
        graph,
        (1, 2),
        0,
        starting_fuel=100,
        starting_nitro_charges=2,
        nitro_activation_indices=(0, 1),
    )

    assert no_fuel.feasible is False
    assert no_fuel.failure_reason == "insufficient fuel for the next edge"
    assert overlap.feasible is False
    assert "while nitro is active" in (overlap.failure_reason or "")


def test_refuelling_limits_availability_and_stop_time() -> None:
    station = Vertex(1, 0, 0, VertexType.FUEL_STATION)
    result = refuel_at_station(station, 60, 40)

    assert result.ending_fuel == 100
    assert result.stop_time == 5
    assert refuel_at_station(station, 100, 0).stop_time == 0
    with pytest.raises(ValueError, match="tank capacity"):
        refuel_at_station(station, 100, 1)
    with pytest.raises(ValueError, match="per-stop"):
        refuel_at_station(station, 0, 41)
    with pytest.raises(ValueError, match="tank capacity"):
        refuel_at_station(station, 90, 20)
    with pytest.raises(ValueError, match="unavailable"):
        refuel_at_station(Vertex(2, 0, 0, VertexType.FUEL_STATION, active=False), 50, 10)


def test_nitro_pickup_collection_respects_availability_and_capacity() -> None:
    pickup = Vertex(1, 0, 0, VertexType.NITRO_PICKUP)
    assert collect_nitro(pickup, 2) == 3
    assert collect_nitro(pickup, 3) == 3
    with pytest.raises(ValueError, match="unavailable"):
        collect_nitro(Vertex(2, 0, 0, VertexType.NITRO_PICKUP, active=False), 0)


def _resource_graph() -> TrackGraph:
    graph = TrackGraph()
    graph.add_vertex(Vertex(0, 0, 0, VertexType.START))
    graph.add_vertex(Vertex(1, 1, 1, VertexType.NITRO_PICKUP))
    graph.add_vertex(Vertex(2, 1, 0, VertexType.FUEL_STATION))
    graph.add_vertex(Vertex(3, 3, 0, VertexType.FINISH))
    graph.add_vertex(Vertex(4, 5, 5, VertexType.NITRO_PICKUP, active=False))
    add_distance_edge(graph, 1, 0, 1, 1)
    add_distance_edge(graph, 2, 0, 2, 1)
    add_distance_edge(graph, 3, 2, 3, 2)
    return graph


def test_pickup_recommendation_uses_reachable_active_round_trip_and_real_fuel() -> None:
    graph = _resource_graph()
    recommendation = recommend_nitro_pickups(
        graph,
        0,
        (),
        3,
        (PickupRequest(1, 10), PickupRequest(4, 99), PickupRequest(99, 50)),
        PickupBudget(2, unit_seconds=1.0),
        distance_cost_model(),
        starting_fuel=100,
        starting_nitro_charges=0,
        method="dp",
    )

    assert recommendation.accepted is True
    assert [item.id for item in recommendation.selection.selected_items] == [1]
    assert recommendation.path == (0, 1, 0, 2, 3)
    assert recommendation.route_resources is not None
    assert recommendation.route_resources.feasible is True
    assert recommendation.ending_nitro_charges == 1
    assert {rejected.vertex_id for rejected in recommendation.rejected_pickups} == {4, 99}
    assert "detour time" in recommendation.budget.interpretation


def test_pickup_recommendation_rejects_physical_fuel_and_nitro_infeasibility() -> None:
    graph = _resource_graph()
    no_fuel = recommend_nitro_pickups(
        graph,
        0,
        (),
        3,
        (PickupRequest(1, 10),),
        PickupBudget(2, unit_seconds=1.0),
        distance_cost_model(),
        starting_fuel=0,
        starting_nitro_charges=0,
    )
    full_nitro = recommend_nitro_pickups(
        graph,
        0,
        (),
        3,
        (PickupRequest(1, 10),),
        PickupBudget(2, unit_seconds=1.0),
        distance_cost_model(),
        starting_fuel=100,
        starting_nitro_charges=3,
    )

    assert no_fuel.accepted is False
    assert no_fuel.rejection_reason == "insufficient fuel for the next edge"
    assert full_nitro.selection.selected_items == ()
    assert full_nitro.accepted is True
    assert full_nitro.ending_nitro_charges == 3
    assert full_nitro.rejected_pickups[0].reason == "nitro capacity is already full"


def test_pickup_selection_rejects_second_constraint_capacity_violation() -> None:
    graph = TrackGraph()
    graph.add_vertex(Vertex(0, 0, 0, VertexType.START))
    graph.add_vertex(Vertex(1, 1, 0, VertexType.NITRO_PICKUP))
    graph.add_vertex(Vertex(2, 0, 1, VertexType.NITRO_PICKUP))
    graph.add_vertex(Vertex(3, 3, 0, VertexType.FINISH))
    add_distance_edge(graph, 1, 0, 1, 1)
    add_distance_edge(graph, 2, 0, 2, 1)
    add_distance_edge(graph, 3, 0, 3, 1)

    result = recommend_nitro_pickups(
        graph,
        0,
        (),
        3,
        (PickupRequest(2, 10), PickupRequest(1, 10)),
        PickupBudget(4, unit_seconds=1.0),
        distance_cost_model(),
        starting_fuel=100,
        starting_nitro_charges=2,
    )

    assert [item.id for item in result.selection.selected_items] == [1, 2]
    assert result.accepted is False
    assert "capacity is not part of the scalar budget" in (result.rejection_reason or "")


def test_station_recommendation_requires_active_station_on_route() -> None:
    graph = _resource_graph()
    route = plan_checkpoint_route(graph, 0, (), 3, distance_cost_model())

    result = validate_refuel_decision(graph, route, 2, 70, 20)
    assert result.starting_fuel == pytest.approx(69)
    assert result.ending_fuel == pytest.approx(89)
    with pytest.raises(ValueError, match="cannot be reached"):
        validate_refuel_decision(graph, route, 2, 0, 20)
    graph.set_service_active(2, False)
    with pytest.raises(ValueError, match="unavailable"):
        validate_refuel_decision(graph, route, 2, 70, 20)
    with pytest.raises(ValueError, match="not on"):
        validate_refuel_decision(graph, route, 4, 70, 20)
