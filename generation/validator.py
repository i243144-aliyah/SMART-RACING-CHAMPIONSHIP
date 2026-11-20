"""Circuit playability validator shared by predefined and generated candidates."""

from __future__ import annotations

from dataclasses import dataclass

from algorithms.dfs import analyze_dfs
from algorithms.shortest_paths import dijkstra
from engine.events import EventEngine
from engine.checkpoints import advance_checkpoint_progress
from engine.resources import simulate_route_resources
from engine.routing import plan_checkpoint_route
from models.circuit import Circuit
from models.costs import CostModel, CostPreset
from models.events import Event, EventType
from models.graph import EdgeStatus, TrackGraph, VertexType
from models.resources import DEFAULT_RESOURCE_RULES


@dataclass(frozen=True, slots=True)
class CircuitValidationReport:
    valid: bool
    errors: tuple[str, ...]
    checkpoint_count: int
    shortcut_count: int
    alternative_path_count: int
    fuel_plan_cost: float | None


def validate_circuit(circuit: Circuit) -> CircuitValidationReport:
    graph = circuit.graph
    errors: list[str] = []
    try:
        start = graph.vertex(circuit.start_vertex_id)
        finish = graph.vertex(circuit.finish_vertex_id)
    except KeyError as exc:
        return CircuitValidationReport(False, (str(exc),), 0, 0, 0, None)
    if start.type is not VertexType.START:
        errors.append("start_vertex_id does not identify a Start vertex")
    if finish.type is not VertexType.FINISH:
        errors.append("finish_vertex_id does not identify a Finish vertex")

    try:
        checkpoints = graph.checkpoints()
    except ValueError as exc:
        checkpoints = ()
        errors.append(str(exc))
    checkpoint_orders = tuple(vertex.checkpoint_order for vertex in checkpoints)
    if len(checkpoints) < 10:
        errors.append("circuit has fewer than 10 mandatory checkpoints")
    if checkpoint_orders != tuple(range(1, len(checkpoints) + 1)):
        errors.append("checkpoint orders must be contiguous from 1")

    shortcuts = tuple(edge for edge in graph.edges() if edge.is_shortcut)
    if len(shortcuts) < 2:
        errors.append("circuit has fewer than 2 shortcuts")
    if any(not edge.directed for edge in shortcuts):
        errors.append("designated shortcuts must declare their legal direction")
    if sum(vertex.type is VertexType.INTERSECTION for vertex in graph.vertices()) < 2:
        errors.append("circuit needs multiple intersections")
    if not any(
        vertex.type is VertexType.DEAD_END
        and len(graph.incident_edge_ids(vertex.id)) == 1
        for vertex in graph.vertices()
    ):
        errors.append("circuit needs a structural dead end")
    if sum(vertex.type is VertexType.FUEL_STATION for vertex in graph.vertices()) < 1:
        errors.append("circuit needs a fuel station")
    if sum(vertex.type is VertexType.NITRO_PICKUP for vertex in graph.vertices()) < 1:
        errors.append("circuit needs a nitro pickup")
    if len({edge.difficulty for edge in graph.edges()}) < 3:
        errors.append("circuit needs several road difficulty levels")
    if not any(edge.obstacle_penalty > 0 for edge in graph.edges()):
        errors.append("circuit needs at least one modeled obstacle")
    if not any(len(graph.incident_edge_ids(vertex.id)) >= 3 for vertex in graph.vertices()):
        errors.append("circuit needs branching/intersections")

    analysis = analyze_dfs(
        graph,
        circuit.start_vertex_id,
        circuit.finish_vertex_id,
        max_alternatives=1,
    )
    if len(analysis.components) != 1:
        errors.append("underlying circuit graph is disconnected")
    if not analysis.has_cycle:
        errors.append("circuit needs at least one cycle")
    alternative_count = len(analysis.alternative_paths)
    if not analysis.main_path or alternative_count < 1:
        errors.append("circuit needs at least two start-finish paths")

    model = CostModel.from_preset(CostPreset.BALANCED)
    checkpoint_ids = tuple(vertex.id for vertex in checkpoints)
    route = plan_checkpoint_route(
        graph,
        circuit.start_vertex_id,
        checkpoint_ids,
        circuit.finish_vertex_id,
        model,
    )
    if not route.found:
        errors.append("ordered checkpoint route is unreachable with directed legality")
    return_route = dijkstra(
        graph,
        circuit.finish_vertex_id,
        circuit.start_vertex_id,
        model,
    )
    if not return_route.found:
        errors.append("finish cannot return to the lap boundary")

    fuel_cost: float | None = None
    if route.found:
        resources = simulate_route_resources(
            graph,
            route.edge_ids,
            circuit.start_vertex_id,
            starting_fuel=DEFAULT_RESOURCE_RULES.fuel_capacity,
            cost_model=model,
        )
        if not resources.feasible:
            errors.append("no feasible full-tank fuel plan for the required route")
        else:
            fuel_cost = resources.fuel_used

    if len(circuit.mst_edge_ids) != graph.vertex_count - 1:
        errors.append("recorded MST backbone does not contain V-1 edges")
    elif any(edge_id not in graph.edge_ids() for edge_id in circuit.mst_edge_ids):
        errors.append("recorded MST edge is missing from the circuit")

    main_path = _route_vertices(
        graph, circuit.start_vertex_id, circuit.opponent_main_route
    )
    if not main_path or main_path[-1] != circuit.finish_vertex_id:
        errors.append("opponent main route must legally reach the finish")
    elif advance_checkpoint_progress(main_path, checkpoint_ids).next_index != len(
        checkpoint_ids
    ):
        errors.append("opponent main route must visit checkpoints in order")
    return_path = _route_vertices(
        graph, circuit.finish_vertex_id, circuit.opponent_return_route
    )
    if not return_path or return_path[-1] != circuit.start_vertex_id:
        errors.append("opponent return route must legally reach the start")
    detour_path: tuple[int, ...] = ()
    fixed_blockage = next(
        (
            event
            for event in circuit.initial_events
            if event.type is EventType.ROAD_BLOCKAGE
        ),
        None,
    )
    if fixed_blockage is not None:
        try:
            original = graph.edge(fixed_blockage.target_id).status
        except KeyError:
            pass
        else:
            try:
                graph.set_edge_status(fixed_blockage.target_id, EdgeStatus.BLOCKED)
                detour_path = _route_vertices(
                    graph, circuit.finish_vertex_id, circuit.opponent_fixed_detour
                )
            finally:
                graph.set_edge_status(fixed_blockage.target_id, original)
    if not detour_path or detour_path[-1] != circuit.start_vertex_id:
        errors.append(
            "opponent fixed detour must legally reach the start under its blockage"
        )
    try:
        designated_shortcut = graph.edge(circuit.designated_shortcut_edge_id)
    except KeyError:
        errors.append("designated opponent shortcut is missing")
    else:
        if not designated_shortcut.is_shortcut:
            errors.append("designated opponent shortcut is not a shortcut edge")

    event_types = {event.type for event in circuit.initial_events}
    if event_types != set(EventType):
        errors.append("circuit schedule must demonstrate all six event types")
    event_engine = EventEngine(graph)
    valid_road_blockages: list[Event] = []
    for event in circuit.initial_events:
        try:
            event_engine.insert(event)
        except (ValueError, KeyError) as exc:
            errors.append(f"invalid event {event.event_id}: {exc}")
        else:
            if event.type is EventType.ROAD_BLOCKAGE:
                valid_road_blockages.append(event)

    for event in valid_road_blockages:
        original = graph.edge(event.target_id).status
        try:
            graph.set_edge_status(event.target_id, EdgeStatus.BLOCKED)
            closure_route = plan_checkpoint_route(
                graph,
                circuit.start_vertex_id,
                checkpoint_ids,
                circuit.finish_vertex_id,
                model,
            )
            closure_return = dijkstra(
                graph,
                circuit.finish_vertex_id,
                circuit.start_vertex_id,
                model,
            )
        finally:
            graph.set_edge_status(event.target_id, original)
        if not closure_route.found or not closure_return.found:
            errors.append(
                f"scheduled blockage of edge {event.target_id} removes required recovery route"
            )

    return CircuitValidationReport(
        valid=not errors,
        errors=tuple(errors),
        checkpoint_count=len(checkpoints),
        shortcut_count=len(shortcuts),
        alternative_path_count=alternative_count,
        fuel_plan_cost=fuel_cost,
    )


def _route_vertices(
    graph: TrackGraph,
    start_vertex_id: int,
    edge_ids: tuple[int, ...],
) -> tuple[int, ...]:
    if not edge_ids:
        return ()
    current = start_vertex_id
    path = [current]
    for edge_id in edge_ids:
        arc = None
        for candidate in graph.neighbors(current):
            if candidate.edge_id == edge_id:
                arc = candidate
                break
        if arc is None:
            return ()
        current = arc.to_id
        path.append(current)
    return tuple(path)

