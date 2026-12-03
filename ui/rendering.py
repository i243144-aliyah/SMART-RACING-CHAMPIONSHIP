"""Vector-only graph and racer rendering shared by planner, race and lab screens.

Roads are drawn as asphalt with a dashed centre line, vertices get one icon per
type, and cars are small shapes that point along the road. Everything here only
READS the graph and snapshots; no routing or race logic lives in this file.
"""

from __future__ import annotations

from functools import lru_cache
from math import atan2, cos, degrees, sin
from pathlib import Path

import pygame

from models.graph import Edge, EdgeStatus, TrackGraph, VertexType
from models.race import RacerSnapshot
from ui.theme import (
    ACCENT,
    ACCENT_2,
    BORDER,
    DANGER,
    GOOD,
    MUTED,
    NITRO,
    PANEL,
    TEXT,
    WARNING,
    text,
)


def _racer_tag_font() -> pygame.font.Font:
    font_path = Path(__file__).resolve().parent / "assets" / "fonts" / "TitilliumWeb-SemiBold.ttf"
    return pygame.font.Font(str(font_path), 15)


VERTEX_COLORS = {
    VertexType.START: GOOD,
    VertexType.FINISH: ACCENT,
    VertexType.CHECKPOINT: ACCENT_2,
    VertexType.INTERSECTION: (148, 163, 184),
    VertexType.FUEL_STATION: (52, 211, 153),
    VertexType.NITRO_PICKUP: NITRO,
    VertexType.DEAD_END: WARNING,
}

CAR_COLORS = ((56, 189, 248), (248, 113, 113), (74, 222, 128), (192, 132, 252))

OIL = (236, 72, 153)
SHORTCUT = (129, 140, 248)
CASING = (5, 8, 16)
INK = (8, 12, 22)

ROAD_STYLE = {
    # state: (asphalt colour, centre-line colour)
    "open": ((44, 56, 78), (150, 175, 210)),
    "shortcut": ((40, 44, 104), (165, 175, 255)),
    "restricted": ((92, 50, 16), WARNING),
    "oil": ((92, 22, 60), OIL),
    "blocked": ((64, 12, 26), DANGER),
}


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
        self.rect = rect
        self.points = {
            vertex.id: pygame.Vector2(
                offset_x + (vertex.x - min_x) * scale,
                offset_y + drawn_h - (vertex.y - min_y) * scale,
            )
            for vertex in vertices
        }
        # Road geometry: straight, or gently curved when a straight road would
        # run through another junction. Cars follow exactly the same curve.
        self._paths: dict[int, list[pygame.Vector2]] = {}
        self._lengths: dict[int, list[float]] = {}
        for edge in graph.edges():
            path = self._build_path(edge.from_id, edge.to_id)
            self._paths[edge.id] = path
            lengths = [0.0]
            for a, b in zip(path, path[1:]):
                lengths.append(lengths[-1] + a.distance_to(b))
            self._lengths[edge.id] = lengths

    def _build_path(self, from_id: int, to_id: int) -> list[pygame.Vector2]:
        a, b = self.points[from_id], self.points[to_id]
        straight = [a, b]
        axis = b - a
        length = axis.length()
        if length < 40:
            return straight
        direction = axis / length
        normal = pygame.Vector2(-direction.y, direction.x)
        push = 0.0
        for vertex_id, p in self.points.items():
            if vertex_id in (from_id, to_id):
                continue
            along = (p - a).dot(direction)
            side = (p - a).dot(normal)
            if 10 < along < length - 10 and abs(side) < 17:
                push += 1.0 if side <= 0 else -1.0
        if push == 0:
            return straight
        offset = max(56.0, min(150.0, length * 0.25))
        safe = self.rect.inflate(-22, -22)
        for sign in ((1.0 if push > 0 else -1.0), (-1.0 if push > 0 else 1.0)):
            control = (a + b) / 2 + normal * (offset * sign)
            peak = (a + b) / 4 + control / 2
            if safe.collidepoint(peak.x, peak.y):
                steps = 28
                return [
                    (1 - t) ** 2 * a + 2 * (1 - t) * t * control + t**2 * b
                    for t in (i / steps for i in range(steps + 1))
                ]
        return straight

    def point(self, vertex_id: int) -> pygame.Vector2:
        return self.points[vertex_id]

    def edge_path(self, edge_id: int) -> list[pygame.Vector2]:
        return self._paths[edge_id]

    def point_on_edge(
        self, edge_id: int, t: float, *, reverse: bool = False
    ) -> tuple[pygame.Vector2, pygame.Vector2]:
        """Return (position, heading) at fraction t along an edge."""
        path = self._paths[edge_id]
        lengths = self._lengths[edge_id]
        t = min(1.0, max(0.0, 1.0 - t if reverse else t))
        target = lengths[-1] * t
        index = 1
        while index < len(lengths) - 1 and lengths[index] < target:
            index += 1
        span = max(1e-6, lengths[index] - lengths[index - 1])
        local = (target - lengths[index - 1]) / span
        position = path[index - 1].lerp(path[index], local)
        heading = path[index] - path[index - 1]
        if heading.length() > 0:
            heading = heading.normalize()
        else:
            heading = pygame.Vector2(1, 0)
        return position, (-heading if reverse else heading)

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


# --- Small drawing helpers -------------------------------------------------
def _lerp_color(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def _stroke(surface: pygame.Surface, points: list[pygame.Vector2], color, width: int) -> None:
    """Thick polyline with round joins and caps."""
    for a, b in zip(points, points[1:]):
        pygame.draw.line(surface, color, a, b, width)
    if width > 2:
        for p in points:
            pygame.draw.circle(surface, color, p, width / 2)


def _dashed(
    surface: pygame.Surface,
    view: GraphView,
    edge_id: int,
    color,
    *,
    dash: float = 8,
    gap: float = 8,
    width: int = 2,
) -> None:
    total = view._lengths[edge_id][-1]
    if total < 1:
        return
    distance = gap / 2
    while distance < total:
        end = min(total, distance + dash)
        p1, _ = view.point_on_edge(edge_id, distance / total)
        p2, _ = view.point_on_edge(edge_id, end / total)
        pygame.draw.line(surface, color, p1, p2, width)
        distance += dash + gap


@lru_cache(maxsize=64)
def _glow(radius: int, color: tuple[int, int, int], strength: int) -> pygame.Surface:
    size = radius * 2
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    for r in range(radius, 0, -1):
        alpha = int(strength * (1 - r / radius) ** 2)
        pygame.draw.circle(surf, (*color, alpha), (radius, radius), r)
    return surf


def _glow_at(surface: pygame.Surface, center, radius: int, color, strength: int = 120) -> None:
    surf = _glow(radius, tuple(color), strength)
    surface.blit(surf, (center[0] - radius, center[1] - radius))


def _chevron(surface: pygame.Surface, position, heading, color, size: float = 6.5) -> None:
    angle = atan2(heading.y, heading.x)
    tip = position + heading * size
    left = position + pygame.Vector2(cos(angle + 2.5), sin(angle + 2.5)) * size
    right = position + pygame.Vector2(cos(angle - 2.5), sin(angle - 2.5)) * size
    pygame.draw.polygon(surface, color, [tip, left, right])


def _badge(surface: pygame.Surface, center, kind: str, font: pygame.font.Font) -> None:
    color = {"blocked": DANGER, "restricted": WARNING, "oil": OIL}[kind]
    c = (int(center[0]), int(center[1]))
    pygame.draw.circle(surface, INK, c, 10)
    pygame.draw.circle(surface, color, c, 10, 2)
    if kind == "blocked":
        pygame.draw.line(surface, TEXT, (c[0] - 4, c[1] - 4), (c[0] + 4, c[1] + 4), 2)
        pygame.draw.line(surface, TEXT, (c[0] - 4, c[1] + 4), (c[0] + 4, c[1] - 4), 2)
    elif kind == "restricted":
        text(surface, font, "!", c, color=TEXT, anchor="center")
    else:
        pygame.draw.polygon(surface, TEXT, [(c[0], c[1] - 6), (c[0] - 4, c[1] + 1), (c[0] + 4, c[1] + 1)])
        pygame.draw.circle(surface, TEXT, (c[0], c[1] + 2), 4)


def _draw_vertex_icon(
    surface: pygame.Surface,
    vertex_type: VertexType,
    center,
    radius: int,
    active: bool,
    font: pygame.font.Font,
    label: str = "",
) -> None:
    color = VERTEX_COLORS[vertex_type] if active else MUTED
    c = (int(center[0]), int(center[1]))
    if vertex_type is VertexType.INTERSECTION:
        pygame.draw.circle(surface, PANEL, c, 7)
        pygame.draw.circle(surface, color, c, 7, 2)
        return
    if vertex_type in (VertexType.CHECKPOINT, VertexType.START, VertexType.FINISH):
        pygame.draw.circle(surface, INK, c, radius + 2)
        pygame.draw.circle(surface, color, c, radius)
        pygame.draw.circle(surface, TEXT, c, radius, 2)
        text(surface, font, label, c, color=INK, anchor="center")
        return
    pygame.draw.circle(surface, INK, c, radius + 2)
    pygame.draw.circle(surface, color, c, radius + 1, 2)
    if vertex_type is VertexType.FUEL_STATION:
        pygame.draw.polygon(surface, color, [(c[0], c[1] - 7), (c[0] - 5, c[1] + 1), (c[0] + 5, c[1] + 1)])
        pygame.draw.circle(surface, color, (c[0], c[1] + 2), 5)
    elif vertex_type is VertexType.NITRO_PICKUP:
        bolt = [(c[0] + 2, c[1] - 8), (c[0] - 5, c[1] + 1), (c[0] - 1, c[1] + 1),
                (c[0] - 3, c[1] + 8), (c[0] + 5, c[1] - 2), (c[0] + 1, c[1] - 2)]
        pygame.draw.polygon(surface, color, bolt)
    else:  # dead end
        pygame.draw.rect(surface, color, (c[0] - 5, c[1] - 2, 10, 4), border_radius=2)


def _vertex_label(vertex) -> str:
    return (
        str(vertex.checkpoint_order)
        if vertex.checkpoint_order is not None
        else "S" if vertex.type is VertexType.START
        else "F" if vertex.type is VertexType.FINISH
        else "$" if vertex.type is VertexType.FUEL_STATION
        else "N" if vertex.type is VertexType.NITRO_PICKUP
        else str(vertex.id)
    )


def _draw_mark(surface: pygame.Surface, center, mark: str | None) -> None:
    """Algorithm-lab overlay: dim = not reached, rings = frontier / expanded / current."""
    if mark is None:
        dim = pygame.Surface((34, 34), pygame.SRCALPHA)
        pygame.draw.circle(dim, (8, 12, 22, 165), (17, 17), 15)
        surface.blit(dim, (center[0] - 17, center[1] - 17))
    elif mark == "frontier":
        pygame.draw.circle(surface, ACCENT, center, 17, 3)
    elif mark == "expanded":
        pygame.draw.circle(surface, GOOD, center, 16, 2)
    elif mark == "current":
        _glow_at(surface, center, 30, ACCENT_2, 190)
        pygame.draw.circle(surface, TEXT, center, 19, 3)


def _label(surface: pygame.Surface, font: pygame.font.Font, value: str, midbottom) -> None:
    width, height = font.size(value)
    pill = pygame.Rect(0, 0, width + 8, 16)
    pill.midbottom = (midbottom[0], midbottom[1] + 2)
    shade = pygame.Surface(pill.size, pygame.SRCALPHA)
    pygame.draw.rect(shade, (6, 10, 20, 200), shade.get_rect(), border_radius=6)
    surface.blit(shade, pill)
    text(surface, font, value, pill.center, color=TEXT, anchor="center")


_glow_layer: dict[tuple[int, int], pygame.Surface] = {}


def draw_graph(
    surface: pygame.Surface,
    graph: TrackGraph,
    rect: pygame.Rect,
    font: pygame.font.Font,
    *,
    highlighted_edges: tuple[int, ...] = (),
    secondary_edges: tuple[int, ...] = (),
    highlighted_vertices: tuple[int, ...] = (),
    vertex_marks: dict | None = None,
    legend: bool = True,
) -> GraphView:
    # Keep the map clear of the legend strip along the bottom.
    layout = pygame.Rect(rect.x, rect.y, rect.width, rect.height - (68 if legend else 0))
    view = GraphView(graph, layout)
    primary = set(highlighted_edges)
    secondary = set(secondary_edges)
    marked = set(highlighted_vertices)
    edges = graph.edges()

    # Layer 1: glow under planned routes (one translucent layer, blitted once).
    key = surface.get_size()
    layer = _glow_layer.get(key)
    if layer is None:
        layer = pygame.Surface(key, pygame.SRCALPHA)
        _glow_layer[key] = layer
    layer.fill((0, 0, 0, 0))
    any_glow = False
    for edge in edges:
        if edge.id in primary or edge.id in secondary:
            glow_color = ACCENT if edge.id in primary else ACCENT_2
            _stroke(layer, view.edge_path(edge.id), (*glow_color, 60), 19)
            any_glow = True
    if any_glow:
        surface.blit(layer, rect.topleft, rect)

    # Layer 2: road casing, asphalt, centre line, direction chevrons.
    states = {edge.id: edge_visual_state(edge) for edge in edges}
    for edge in edges:
        _stroke(surface, view.edge_path(edge.id), CASING, 13)
    for edge in edges:
        state = states[edge.id]
        asphalt, centre = ROAD_STYLE[state]
        if edge.id in primary:
            asphalt, centre = (104, 74, 10), ACCENT
        elif edge.id in secondary:
            asphalt, centre = (8, 72, 92), ACCENT_2
        path = view.edge_path(edge.id)
        _stroke(surface, path, asphalt, 9)
        if state == "open" and edge.id not in primary and edge.id not in secondary:
            centre = _lerp_color((150, 175, 210), (244, 214, 110), (edge.difficulty - 1) / 4)
        if state == "blocked":
            _dashed(surface, view, edge.id, centre, dash=12, gap=8, width=3)
        else:
            _dashed(surface, view, edge.id, centre, width=2)
        endpoints = (graph.vertex(edge.from_id), graph.vertex(edge.to_id))
        is_lap_transfer = {vertex.type for vertex in endpoints} == {VertexType.START, VertexType.FINISH}
        if is_lap_transfer:
            _dashed(surface, view, edge.id, ACCENT, dash=10, gap=7, width=4)
            position, _ = view.point_on_edge(edge.id, 0.5)
            pygame.draw.circle(surface, (8, 12, 22), position, 11)
            pygame.draw.circle(surface, ACCENT, position, 10, 2)
            pygame.draw.line(surface, ACCENT, (position[0] - 4, position[1]), (position[0] + 4, position[1]), 2)
        if edge.directed:
            for fraction in (0.38, 0.62):
                position, heading = view.point_on_edge(edge.id, fraction)
                _chevron(surface, position, heading, (222, 232, 250))
    for edge in edges:
        state = states[edge.id]
        if state in ("blocked", "restricted", "oil"):
            position, _ = view.point_on_edge(edge.id, 0.5)
            _badge(surface, position, state, font)

    # Layer 3: vertices with icons and labels.
    for vertex in graph.vertices():
        point = view.point(vertex.id)
        center = (int(point.x), int(point.y))
        radius = 13 if vertex.id in marked else 11
        if vertex.id in marked and vertex.active:
            _glow_at(surface, center, 26, VERTEX_COLORS[vertex.type], 150)
        label = _vertex_label(vertex)
        _draw_vertex_icon(surface, vertex.type, center, radius, vertex.active, font, label)
        if vertex_marks is not None:
            _draw_mark(surface, center, vertex_marks.get(vertex.id))
        if vertex.type not in (VertexType.CHECKPOINT, VertexType.START, VertexType.FINISH):
            _label(surface, font, label, (center[0], center[1] - 15))

    if legend:
        draw_legend(surface, rect, font)
    return view


def draw_legend(surface: pygame.Surface, rect: pygame.Rect, font: pygame.font.Font) -> None:
    """Slim two-row key along the bottom of the map explaining every symbol."""
    nodes = (
        (VertexType.START, "Start"),
        (VertexType.FINISH, "Finish"),
        (VertexType.CHECKPOINT, "Checkpoint"),
        (VertexType.FUEL_STATION, "Fuel station"),
        (VertexType.NITRO_PICKUP, "Nitro pickup"),
        (VertexType.DEAD_END, "Dead end"),
    )
    roads = (
        ("open", "Open road"),
        ("shortcut", "Shortcut"),
        ("blocked", "Blocked"),
        ("restricted", "Restricted"),
        ("oil", "Oil spill"),
        ("route", "Route"),
    )
    box = pygame.Rect(rect.x + 12, rect.bottom - 12 - 54, rect.width - 24, 54)
    shade = pygame.Surface(box.size, pygame.SRCALPHA)
    pygame.draw.rect(shade, (6, 10, 20, 215), shade.get_rect(), border_radius=10)
    surface.blit(shade, box)
    pygame.draw.rect(surface, BORDER, box, 1, border_radius=10)
    column = (box.width - 24) / 6
    for index, (vertex_type, label) in enumerate(nodes):
        x = box.x + 14 + index * column
        glyph = "S" if vertex_type is VertexType.START else "F" if vertex_type is VertexType.FINISH else ""
        _draw_vertex_icon(surface, vertex_type, (x + 8, box.y + 15), 7, True, font, glyph)
        text(surface, font, label, (x + 22, box.y + 15), color=TEXT, anchor="midleft")
    for index, (kind, label) in enumerate(roads):
        x = box.x + 14 + index * column
        y = box.y + 38
        asphalt, centre = (104, 74, 10), ACCENT
        if kind != "route":
            asphalt, centre = ROAD_STYLE[kind]
        pygame.draw.line(surface, CASING, (x - 1, y), (x + 17, y), 10)
        pygame.draw.line(surface, asphalt, (x, y), (x + 16, y), 6)
        pygame.draw.line(surface, centre, (x + 2, y), (x + 14, y), 2)
        text(surface, font, label, (x + 22, y), color=TEXT, anchor="midleft")


def draw_racers(
    surface: pygame.Surface,
    graph: TrackGraph,
    view: GraphView,
    racers: tuple[RacerSnapshot, ...],
) -> None:
    lateral = (-7.0, 7.0, -7.0, 7.0)
    behind = (0.0, 0.0, 14.0, 14.0)
    label_font = _racer_tag_font()
    for racer in racers:
        if racer.current_edge_id is None:
            point = view.point(racer.current_vertex_id)
            heading = pygame.Vector2(1, 0)
        else:
            edge = graph.edge(racer.current_edge_id)
            reverse = racer.current_vertex_id != edge.from_id
            point, heading = view.point_on_edge(
                edge.id, racer.edge_progress, reverse=reverse
            )
        slot = racer.id % len(lateral)
        side = pygame.Vector2(-heading.y, heading.x)
        center = point + side * lateral[slot] - heading * behind[slot]
        color = CAR_COLORS[racer.id % len(CAR_COLORS)]
        _draw_car(surface, center, heading, color, is_player=racer.id == 0)
        tag = racer.name.upper()
        label_width = label_font.size(tag)[0]
        tag_rect = pygame.Rect(0, 0, label_width + 12, 20)
        tag_rect.midbottom = (int(center.x), int(point.y - 12 - slot * 22))
        tag_rect.clamp_ip(view.rect)
        pygame.draw.rect(surface, (7, 11, 20), tag_rect, border_radius=7)
        pygame.draw.rect(surface, color, tag_rect, 1, border_radius=7)
        text(surface, label_font, tag, tag_rect.center, color=TEXT, anchor="center")


def _draw_car(surface: pygame.Surface, center, heading, color, *, is_player: bool) -> None:
    angle = atan2(heading.y, heading.x)
    forward = pygame.Vector2(cos(angle), sin(angle))
    right = pygame.Vector2(-forward.y, forward.x)

    def at(x: float, y: float) -> pygame.Vector2:
        return center + forward * x + right * y

    if is_player:
        _glow_at(surface, (int(center.x), int(center.y)), 22, color, 170)
    body = [at(10, -3), at(7, -5), at(-8, -5), at(-10, -3), at(-10, 3), at(-8, 5), at(7, 5), at(10, 3)]
    pygame.draw.polygon(surface, (6, 10, 18), [at(11.5, -4.5), at(8, -6.5), at(-9, -6.5), at(-11.5, -4.5),
                                                at(-11.5, 4.5), at(-9, 6.5), at(8, 6.5), at(11.5, 4.5)])
    pygame.draw.polygon(surface, color, body)
    pygame.draw.polygon(surface, (14, 22, 38), [at(4, -3.5), at(-2, -3.5), at(-2, 3.5), at(4, 3.5)])
    pygame.draw.circle(surface, (255, 244, 200), at(9, -3), 1.6)
    pygame.draw.circle(surface, (255, 244, 200), at(9, 3), 1.6)
    if is_player:
        pygame.draw.polygon(surface, TEXT, body, 1)