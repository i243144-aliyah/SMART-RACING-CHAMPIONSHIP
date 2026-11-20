"""Predefined circuit construction using mandatory MST and backtracking roles."""

from __future__ import annotations

from dataclasses import replace
from math import hypot

from algorithms.mst import CandidateRoad, kruskal_mst
from algorithms.shortest_paths import dijkstra
from data.tracks.predefined import CircuitTemplate, ExtraRoadSpec, PREDEFINED_TEMPLATES
from engine.routing import plan_checkpoint_route
from generation.backtracking import (
    PlacementRequest,
    SpacingRule,
    place_roles_with_retries,
)
from models.circuit import Circuit
from models.costs import CostModel, CostPreset
from models.events import Event, EventType
from models.graph import Edge, EdgeStatus, TrackGraph, Vertex, VertexType


class CircuitBuildError(RuntimeError):
    pass


def _candidate_roads(template: CircuitTemplate) -> tuple[CandidateRoad, ...]:
    roads: list[CandidateRoad] = []
    edge_id = 0
    for vertex_id in range(11):
        roads.append(CandidateRoad(edge_id, vertex_id, vertex_id + 1, 1.0))
        edge_id += 1
    for branch_index, attachment in enumerate(template.branch_attachments):
        roads.append(CandidateRoad(edge_id, attachment, 12 + branch_index, 1.5))
        edge_id += 1
    # High-weight candidate alternatives prove Kruskal is selecting a backbone,
    # not merely accepting an already reduced edge list.
    roads.extend(
        (
            CandidateRoad(50, 0, 5, 100.0),
            CandidateRoad(51, 3, 8, 100.0),
            CandidateRoad(52, 7, 11, 100.0),
        )
    )
    return tuple(roads)


def _edge_from_endpoints(
    template: CircuitTemplate,
    edge_id: int,
    from_id: int,
    to_id: int,
    *,
    directed: bool = False,
    shortcut: bool = False,
) -> Edge:
    start = template.coordinates[from_id]
    end = template.coordinates[to_id]
    distance = hypot(start[0] - end[0], start[1] - end[1])
    difficulty = 1 + ((edge_id + template.seed) % 5)
    return Edge(
        id=edge_id,
        from_id=from_id,
        to_id=to_id,
        distance=distance,
        base_time=distance / 8.0 + 0.5,
        fuel_cost=1.0 + (edge_id % 3) * 0.25,
        difficulty=difficulty,
        is_shortcut=shortcut,
        directed=directed,
    )


def _topology_graph(
    template: CircuitTemplate,
    mst_roads: tuple[CandidateRoad, ...],
) -> TrackGraph:
    graph = TrackGraph()
    for vertex_id, (x, y) in enumerate(template.coordinates):
        vertex_type = (
            VertexType.START
            if vertex_id == 0
            else VertexType.FINISH if vertex_id == 11 else VertexType.INTERSECTION
        )
        graph.add_vertex(Vertex(vertex_id, x, y, vertex_type))
    for road in mst_roads:
        graph.add_edge(
            _edge_from_endpoints(template, road.id, road.from_id, road.to_id)
        )
    for road in template.extra_roads:
        graph.add_edge(
            _edge_from_endpoints(
                template,
                road.edge_id,
                road.from_id,
                road.to_id,
                directed=road.directed,
                shortcut=road.shortcut,
            )
        )
    return graph


def _placement_requests(
    topology: TrackGraph,
    mst_edge_ids: tuple[int, ...],
) -> tuple[PlacementRequest, ...]:
    requests: list[PlacementRequest] = [
        PlacementRequest(
            f"checkpoint_{order}",
            VertexType.CHECKPOINT,
            (order,),
            checkpoint_order=order,
            min_degree=2,
        )
        for order in range(1, 11)
    ]
    service_slots = (12, 13, 14, 15)
    requests.extend(
        (
            PlacementRequest("fuel_a", VertexType.FUEL_STATION, service_slots),
            PlacementRequest("fuel_b", VertexType.FUEL_STATION, service_slots),
            PlacementRequest("nitro_a", VertexType.NITRO_PICKUP, service_slots),
            PlacementRequest("nitro_b", VertexType.NITRO_PICKUP, service_slots),
            PlacementRequest(
                "dead_end",
                VertexType.DEAD_END,
                (16,),
                min_degree=1,
                max_degree=1,
            ),
        )
    )
    obstacle_slots = tuple(
        vertex_id
        for vertex_id in topology.vertex_ids()
        if vertex_id >= 17
        and any(
            edge_id not in mst_edge_ids
            and not topology.edge(edge_id).is_shortcut
            for edge_id in topology.incident_edge_ids(
                vertex_id, include_blocked=True
            )
        )
    )
    if not obstacle_slots:
        raise CircuitBuildError("topology has no safe non-MST obstacle location")
    requests.append(
        PlacementRequest(
            "obstacle",
            VertexType.INTERSECTION,
            obstacle_slots,
            min_degree=2,
        )
    )
    return tuple(requests)


def _obstacle_edge_id(
    topology: TrackGraph,
    anchor_vertex_id: int,
    mst_edge_ids: tuple[int, ...],
) -> int:
    for edge_id in topology.incident_edge_ids(
        anchor_vertex_id, include_blocked=True
    ):
        edge = topology.edge(edge_id)
        if edge_id not in mst_edge_ids and not edge.is_shortcut:
            return edge_id
    raise CircuitBuildError(
        f"obstacle anchor {anchor_vertex_id} has no safe non-MST road"
    )


def _materialize_graph(
    template: CircuitTemplate,
    topology: TrackGraph,
    assignments,
    mst_edge_ids: tuple[int, ...],
) -> TrackGraph:
    assigned = {assignment.vertex_id: assignment for assignment in assignments}
    graph = TrackGraph()
    for vertex_id, (x, y) in enumerate(template.coordinates):
        if vertex_id == 0:
            vertex = Vertex(vertex_id, x, y, VertexType.START)
        elif vertex_id == 11:
            vertex = Vertex(vertex_id, x, y, VertexType.FINISH)
        elif vertex_id in assigned:
            assignment = assigned[vertex_id]
            vertex = Vertex(
                vertex_id,
                x,
                y,
                assignment.vertex_type,
                checkpoint_order=assignment.checkpoint_order,
                active=assignment.vertex_type is not VertexType.NITRO_PICKUP,
            )
        else:
            vertex = Vertex(vertex_id, x, y, VertexType.INTERSECTION)
        graph.add_vertex(vertex)
    obstacle_edge_ids = {
        _obstacle_edge_id(topology, assignment.vertex_id, mst_edge_ids)
        for assignment in assignments
        if assignment.key == "obstacle"
    }
    for edge in topology.edges():
        graph.add_edge(
            replace(edge, obstacle_penalty=1.0)
            if edge.id in obstacle_edge_ids
            else edge
        )
    return graph


def _initial_events(graph: TrackGraph) -> tuple[Event, ...]:
    fuel_ids = tuple(
        vertex.id for vertex in graph.vertices() if vertex.type is VertexType.FUEL_STATION
    )
    nitro_ids = tuple(
        vertex.id for vertex in graph.vertices() if vertex.type is VertexType.NITRO_PICKUP
    )
    return (
        Event(0, EventType.ROAD_BLOCKAGE, 30.0, 0, 100, duration=12.0, enabled=True),
        Event(1, EventType.SHORTCUT_TOGGLE, 20.0, 1, 101, duration=10.0, enabled=False),
        Event(2, EventType.OIL_SPILL, 15.0, 2, 3, duration=20.0, magnitude=2),
        Event(3, EventType.SPEED_RESTRICTION, 15.0, 3, 4, duration=15.0, magnitude=2.0),
        Event(
            4,
            EventType.FUEL_STATION_AVAILABILITY,
            25.0,
            4,
            fuel_ids[0],
            duration=30.0,
            enabled=False,
        ),
        Event(
            5,
            EventType.NITRO_BOOSTER,
            15.0,
            5,
            nitro_ids[0],
            duration=25.0,
            enabled=True,
        ),
    )


def _opponent_route_metadata(
    graph: TrackGraph,
    events: tuple[Event, ...],
) -> tuple[tuple[int, ...], tuple[int, ...], tuple[int, ...], int | None]:
    model = CostModel.from_preset(CostPreset.BALANCED)
    checkpoint_ids = tuple(vertex.id for vertex in graph.checkpoints())
    main = plan_checkpoint_route(graph, 0, checkpoint_ids, 11, model)
    return_route = dijkstra(graph, 11, 0, model)
    detour: tuple[int, ...] = ()
    for event in events:
        if event.type is not EventType.ROAD_BLOCKAGE:
            continue
        original = graph.edge(event.target_id).status
        try:
            graph.set_edge_status(event.target_id, EdgeStatus.BLOCKED)
            result = dijkstra(graph, 11, 0, model)
            if result.found:
                detour = result.edge_ids
        finally:
            graph.set_edge_status(event.target_id, original)
        break
    shortcut_id = None
    for edge in graph.edges():
        if edge.is_shortcut:
            shortcut_id = edge.id
            break
    return (
        main.edge_ids if main.found else (),
        return_route.edge_ids if return_route.found else (),
        detour,
        shortcut_id,
    )


def build_predefined_circuit(
    template: CircuitTemplate,
    *,
    max_retries: int = 100,
    validate: bool = True,
) -> Circuit:
    if max_retries < 1:
        raise ValueError("max_retries must be positive")
    vertex_ids = tuple(range(len(template.coordinates)))
    mst = kruskal_mst(vertex_ids, _candidate_roads(template))
    if not mst.connected:
        raise CircuitBuildError(
            f"{template.name}: candidate graph is disconnected; got a forest with "
            f"{mst.component_count} components"
        )
    topology = _topology_graph(template, mst.edges)
    mst_edge_ids = tuple(road.id for road in mst.edges)
    requests = _placement_requests(topology, mst_edge_ids)
    last_failure = "no candidate was attempted"
    for attempt in range(max_retries):
        placement = place_roles_with_retries(
            topology,
            requests,
            spacing_rules=(
                SpacingRule(VertexType.FUEL_STATION, 2),
                SpacingRule(VertexType.NITRO_PICKUP, 2),
            ),
            base_seed=template.seed + attempt,
            max_retries=1,
        )
        if not placement.success:
            last_failure = placement.failure_reason or "role placement failed"
            continue
        graph = _materialize_graph(
            template,
            topology,
            placement.assignments,
            mst_edge_ids,
        )
        initial_events = _initial_events(graph)
        main_route, return_route, fixed_detour, shortcut_id = _opponent_route_metadata(
            graph, initial_events
        )
        circuit = Circuit(
            name=template.name,
            graph=graph,
            start_vertex_id=0,
            finish_vertex_id=11,
            initial_events=initial_events,
            mst_edge_ids=mst_edge_ids,
            construction_seed=placement.seed,
            placement_attempts=attempt + 1,
            opponent_main_route=main_route,
            opponent_return_route=return_route,
            opponent_fixed_detour=fixed_detour,
            designated_shortcut_edge_id=shortcut_id,
        )
        if not validate:
            return circuit

        from generation.validator import validate_circuit

        report = validate_circuit(circuit)
        if report.valid:
            return circuit
        last_failure = "; ".join(report.errors)
    raise CircuitBuildError(
        f"{template.name}: no valid candidate after {max_retries} attempts: "
        f"{last_failure}"
    )


def build_all_predefined_circuits() -> tuple[Circuit, ...]:
    return tuple(build_predefined_circuit(template) for template in PREDEFINED_TEMPLATES)

