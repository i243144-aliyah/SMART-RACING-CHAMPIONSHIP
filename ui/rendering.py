"""Vector-only graph and racer rendering shared by planner and race screens."""

from __future__ import annotations

from math import atan2, cos, sin

import pygame

from models.graph import Edge, EdgeStatus, TrackGraph, VertexType
from models.race import RacerSnapshot
from ui.theme import ACCENT, ACCENT_2, DANGER, GOOD, MUTED, TEXT, WARNING, text


VERTEX_COLORS = {
    VertexType.START: GOOD,
    VertexType.FINISH: ACCENT,
    VertexType.CHECKPOINT: ACCENT_2,
    VertexType.INTERSECTION: (148, 163, 184),
    VertexType.FUEL_STATION: (52, 211, 153),
    VertexType.NITRO_PICKUP: (192, 132, 252),
    VertexType.DEAD_END: WARNING,
}

CAR_COLORS = ((56, 189, 248), (248, 113, 113), (74, 222, 128), (192, 132, 252))


class GraphView:
    def __init__(self, graph: TrackGraph, rect: pygame.Rect, *, padding: int = 34) -> None:
        vertices = graph.vertices()
        min_x = min(vertex.x for vertex in vertices)
        max_x = max(vertex.x for vertex in vertices)
        min_y = min(vertex.y for vertex in vertices)
        max_y = max(vertex.y for vertex in vertices)
        span_x = max(1.0, max_x - min_x)
        span_y = max(1.0, max_y - min_y)
        usable_w = max(1, rect.width - padding * 2)
        usable_h = max(1, rect.height - padding * 2)
        scale = min(usable_w / span_x, usable_h / span_y)
        drawn_w = span_x * scale
        drawn_h = span_y * scale
        offset_x = rect.x + (rect.width - drawn_w) / 2
        offset_y = rect.y + (rect.height - drawn_h) / 2
        self.points = {
            vertex.id: pygame.Vector2(
                offset_x + (vertex.x - min_x) * scale,
                offset_y + drawn_h - (vertex.y - min_y) * scale,
            )
            for vertex in vertices
        }

    def point(self, vertex_id: int) -> pygame.Vector2:
        return self.points[vertex_id]

    def closest_vertex(self, position: tuple[int, int], radius: float = 18) -> int | None:
        click = pygame.Vector2(position)
        chosen: int | None = None
        distance = radius
        for vertex_id, point in self.points.items():
            candidate = click.distance_to(point)
            if candidate <= distance:
                chosen = vertex_id
                distance = candidate
        return chosen


def draw_graph(
    surface: pygame.Surface,
    graph: TrackGraph,
    rect: pygame.Rect,
    font: pygame.font.Font,
    *,
    highlighted_edges: tuple[int, ...] = (),
    secondary_edges: tuple[int, ...] = (),
    highlighted_vertices: tuple[int, ...] = (),
) -> GraphView:
    view = GraphView(graph, rect)
    highlighted_edge_set = set(highlighted_edges)
    secondary_edge_set = set(secondary_edges)
    highlighted_vertex_set = set(highlighted_vertices)
    for edge in graph.edges():
        start = view.point(edge.from_id)
        end = view.point(edge.to_id)
        if edge.id in highlighted_edge_set:
            color, width = ACCENT, 5
        elif edge.id in secondary_edge_set:
            color, width = (244, 114, 182), 5
        else:
            state = edge_visual_state(edge)
            color, width = {
                "blocked": (DANGER, 4),
                "restricted": (WARNING, 4),
                "oil": ((244, 114, 182), 5),
                "shortcut": ((192, 132, 252), 3),
                "open": ((84, 103, 128), 3),
            }[state]
        pygame.draw.line(surface, color, start, end, width)
        if edge.directed:
            _draw_arrow(surface, start, end, color)

    for vertex in graph.vertices():
        point = view.point(vertex.id)
        radius = 11 if vertex.id in highlighted_vertex_set else 8
        color = VERTEX_COLORS[vertex.type]
        if not vertex.active:
            color = MUTED
        pygame.draw.circle(surface, color, point, radius)
        pygame.draw.circle(surface, TEXT, point, radius, 1)
        label = (
            str(vertex.checkpoint_order)
            if vertex.checkpoint_order is not None
            else "S" if vertex.type is VertexType.START
            else "F" if vertex.type is VertexType.FINISH
            else "$" if vertex.type is VertexType.FUEL_STATION
            else "N" if vertex.type is VertexType.NITRO_PICKUP
            else str(vertex.id)
        )
        text(surface, font, label, (int(point.x), int(point.y - 16)), anchor="midbottom")
    return view


def edge_visual_state(edge: Edge) -> str:
    """Return the explicit renderer state used by legends and tests."""
    if edge.status is EdgeStatus.BLOCKED:
        return "blocked"
    if edge.status is EdgeStatus.RESTRICTED or edge.speed_cap is not None:
        return "restricted"
    if edge.difficulty_modifier > 0:
        return "oil"
    if edge.is_shortcut:
        return "shortcut"
    return "open"


def draw_racers(
    surface: pygame.Surface,
    graph: TrackGraph,
    view: GraphView,
    racers: tuple[RacerSnapshot, ...],
) -> None:
    offsets = ((-7, -7), (7, -7), (-7, 7), (7, 7))
    for racer in racers:
        if racer.current_edge_id is None:
            point = view.point(racer.current_vertex_id)
        else:
            edge = graph.edge(racer.current_edge_id)
            if racer.current_vertex_id == edge.from_id:
                start_id, end_id = edge.from_id, edge.to_id
            else:
                start_id, end_id = edge.to_id, edge.from_id
            start = view.point(start_id)
            end = view.point(end_id)
            point = start.lerp(end, racer.edge_progress)
        offset = offsets[racer.id % len(offsets)]
        center = (int(point.x + offset[0]), int(point.y + offset[1]))
        pygame.draw.circle(surface, CAR_COLORS[racer.id % len(CAR_COLORS)], center, 7)
        pygame.draw.circle(surface, TEXT, center, 7, 1)


def _draw_arrow(
    surface: pygame.Surface,
    start: pygame.Vector2,
    end: pygame.Vector2,
    color: tuple[int, int, int],
) -> None:
    midpoint = start.lerp(end, 0.62)
    angle = atan2(end.y - start.y, end.x - start.x)
    points = [
        midpoint,
        midpoint + pygame.Vector2(cos(angle + 2.55), sin(angle + 2.55)) * 9,
        midpoint + pygame.Vector2(cos(angle - 2.55), sin(angle - 2.55)) * 9,
    ]
    pygame.draw.polygon(surface, color, points)
