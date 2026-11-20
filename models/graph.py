"""Validated sparse track graph models.

Topology is stored once as adjacency lists of edge IDs. Dynamic edge status and
service availability replace immutable records in their indexes, so neither
operation rebuilds the adjacency structure.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from enum import Enum
from math import isfinite
from typing import Iterator


class VertexType(str, Enum):
    START = "Start"
    FINISH = "Finish"
    CHECKPOINT = "Checkpoint"
    INTERSECTION = "Intersection"
    FUEL_STATION = "FuelStation"
    NITRO_PICKUP = "NitroPickup"
    DEAD_END = "DeadEnd"


class EdgeStatus(str, Enum):
    OPEN = "Open"
    BLOCKED = "Blocked"
    RESTRICTED = "Restricted"


SERVICE_VERTEX_TYPES = frozenset(
    {VertexType.FUEL_STATION, VertexType.NITRO_PICKUP}
)


def _require_non_negative_int(value: int, field_name: str) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{field_name} must be a non-negative integer")


def _require_finite_number(value: float, field_name: str) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{field_name} must be a finite number")
    if not isfinite(float(value)):
        raise ValueError(f"{field_name} must be a finite number")


@dataclass(frozen=True, slots=True)
class Vertex:
    """A track vertex with the fields defined by Section 3.1."""

    id: int
    x: float
    y: float
    type: VertexType
    checkpoint_order: int | None = None
    active: bool = True

    def __post_init__(self) -> None:
        _require_non_negative_int(self.id, "vertex id")
        _require_finite_number(self.x, "x")
        _require_finite_number(self.y, "y")
        if not isinstance(self.type, VertexType):
            raise ValueError("vertex type must be a VertexType")
        if not isinstance(self.active, bool):
            raise ValueError("active must be a boolean")
        if self.type is VertexType.CHECKPOINT:
            if (
                isinstance(self.checkpoint_order, bool)
                or not isinstance(self.checkpoint_order, int)
                or self.checkpoint_order < 1
            ):
                raise ValueError("checkpoint vertices require a positive checkpoint_order")
        elif self.checkpoint_order is not None:
            raise ValueError("only checkpoint vertices may have checkpoint_order")
        if self.type not in SERVICE_VERTEX_TYPES and not self.active:
            raise ValueError("only service vertices may be inactive")


@dataclass(frozen=True, slots=True)
class Edge:
    """A road edge with immutable base attributes and replaceable status."""

    id: int
    from_id: int
    to_id: int
    distance: float
    base_time: float
    fuel_cost: float
    difficulty: int
    status: EdgeStatus = EdgeStatus.OPEN
    is_shortcut: bool = False
    directed: bool = False
    obstacle_penalty: float = 0.0
    difficulty_modifier: int = 0
    speed_cap: float | None = None

    def __post_init__(self) -> None:
        _require_non_negative_int(self.id, "edge id")
        _require_non_negative_int(self.from_id, "from_id")
        _require_non_negative_int(self.to_id, "to_id")
        for name, value in (
            ("distance", self.distance),
            ("base_time", self.base_time),
            ("fuel_cost", self.fuel_cost),
            ("obstacle_penalty", self.obstacle_penalty),
        ):
            _require_finite_number(value, name)
            if value < 0:
                raise ValueError(f"{name} must be non-negative")
        if isinstance(self.difficulty, bool) or not isinstance(self.difficulty, int):
            raise ValueError("difficulty must be an integer from 1 to 5")
        if not 1 <= self.difficulty <= 5:
            raise ValueError("difficulty must be an integer from 1 to 5")
        if (
            isinstance(self.difficulty_modifier, bool)
            or not isinstance(self.difficulty_modifier, int)
            or self.difficulty_modifier < 0
        ):
            raise ValueError("difficulty_modifier must be a non-negative integer")
        if self.speed_cap is not None:
            _require_finite_number(self.speed_cap, "speed_cap")
            if self.speed_cap <= 0:
                raise ValueError("speed_cap must be positive when present")
        if not isinstance(self.status, EdgeStatus):
            raise ValueError("status must be an EdgeStatus")
        if not isinstance(self.is_shortcut, bool) or not isinstance(self.directed, bool):
            raise ValueError("is_shortcut and directed must be booleans")


@dataclass(frozen=True, slots=True)
class Arc:
    """One legal direction through an edge in an adjacency list."""

    edge_id: int
    from_id: int
    to_id: int


class TrackGraph:
    """Sparse deterministic adjacency-list representation of a circuit."""

    def __init__(self) -> None:
        self._vertices: dict[int, Vertex] = {}
        self._edges: dict[int, Edge] = {}
        self._adjacency: dict[int, list[Arc]] = {}
        self._incident_edges: dict[int, list[int]] = {}

    @property
    def vertex_count(self) -> int:
        return len(self._vertices)

    @property
    def edge_count(self) -> int:
        return len(self._edges)

    @property
    def topology_token(self) -> tuple[int, ...]:
        """Stable edge-ID token useful for proving updates did not rebuild topology."""
        return tuple(self._edges)

    def add_vertex(self, vertex: Vertex) -> None:
        if vertex.id in self._vertices:
            raise ValueError(f"duplicate vertex id {vertex.id}")
        self._vertices[vertex.id] = vertex
        self._adjacency[vertex.id] = []
        self._incident_edges[vertex.id] = []

    def add_edge(self, edge: Edge) -> None:
        if edge.id in self._edges:
            raise ValueError(f"duplicate edge id {edge.id}")
        if edge.from_id not in self._vertices or edge.to_id not in self._vertices:
            raise ValueError("edge endpoints must already exist in the graph")
        self._edges[edge.id] = edge
        self._insert_arc(Arc(edge.id, edge.from_id, edge.to_id))
        if not edge.directed and edge.from_id != edge.to_id:
            self._insert_arc(Arc(edge.id, edge.to_id, edge.from_id))
        self._insert_incident(edge.from_id, edge.id)
        if edge.to_id != edge.from_id:
            self._insert_incident(edge.to_id, edge.id)

    def _insert_arc(self, arc: Arc) -> None:
        arcs = self._adjacency[arc.from_id]
        index = 0
        key = (arc.to_id, arc.edge_id)
        while index < len(arcs) and (arcs[index].to_id, arcs[index].edge_id) < key:
            index += 1
        arcs.insert(index, arc)

    def _insert_incident(self, vertex_id: int, edge_id: int) -> None:
        edge_ids = self._incident_edges[vertex_id]
        index = 0
        while index < len(edge_ids) and edge_ids[index] < edge_id:
            index += 1
        edge_ids.insert(index, edge_id)

    def vertex(self, vertex_id: int) -> Vertex:
        try:
            return self._vertices[vertex_id]
        except KeyError as exc:
            raise KeyError(f"unknown vertex id {vertex_id}") from exc

    def edge(self, edge_id: int) -> Edge:
        try:
            return self._edges[edge_id]
        except KeyError as exc:
            raise KeyError(f"unknown edge id {edge_id}") from exc

    def vertices(self) -> tuple[Vertex, ...]:
        return tuple(self._vertices[vertex_id] for vertex_id in self.vertex_ids())

    def edges(self) -> tuple[Edge, ...]:
        return tuple(self._edges[edge_id] for edge_id in self.edge_ids())

    def vertex_ids(self) -> tuple[int, ...]:
        return tuple(self._ordered_ids(self._vertices))

    def edge_ids(self) -> tuple[int, ...]:
        return tuple(self._ordered_ids(self._edges))

    @staticmethod
    def _ordered_ids(values: dict[int, object]) -> list[int]:
        ordered: list[int] = []
        for value in values:
            index = 0
            while index < len(ordered) and ordered[index] < value:
                index += 1
            ordered.insert(index, value)
        return ordered

    def neighbors(self, vertex_id: int, *, include_blocked: bool = False) -> tuple[Arc, ...]:
        self.vertex(vertex_id)
        if include_blocked:
            return tuple(self._adjacency[vertex_id])
        return tuple(
            arc
            for arc in self._adjacency[vertex_id]
            if self._edges[arc.edge_id].status is not EdgeStatus.BLOCKED
        )

    def incident_edge_ids(
        self, vertex_id: int, *, include_blocked: bool = False
    ) -> tuple[int, ...]:
        self.vertex(vertex_id)
        if include_blocked:
            return tuple(self._incident_edges[vertex_id])
        return tuple(
            edge_id
            for edge_id in self._incident_edges[vertex_id]
            if self._edges[edge_id].status is not EdgeStatus.BLOCKED
        )

    def weak_neighbors(self, vertex_id: int) -> tuple[int, ...]:
        """Return traversable neighbors while ignoring direction for components."""
        neighbors: list[int] = []
        for edge_id in self.incident_edge_ids(vertex_id):
            edge = self._edges[edge_id]
            other = edge.to_id if edge.from_id == vertex_id else edge.from_id
            if other not in neighbors:
                index = 0
                while index < len(neighbors) and neighbors[index] < other:
                    index += 1
                neighbors.insert(index, other)
        return tuple(neighbors)

    def set_edge_status(self, edge_id: int, status: EdgeStatus) -> None:
        if not isinstance(status, EdgeStatus):
            raise ValueError("status must be an EdgeStatus")
        edge = self.edge(edge_id)
        self._edges[edge_id] = replace(edge, status=status)

    def set_edge_effects(
        self,
        edge_id: int,
        *,
        difficulty_modifier: int = 0,
        speed_cap: float | None = None,
    ) -> None:
        """Replace aggregate runtime modifiers without rebuilding topology."""
        edge = self.edge(edge_id)
        self._edges[edge_id] = replace(
            edge,
            difficulty_modifier=difficulty_modifier,
            speed_cap=speed_cap,
        )

    def set_service_active(self, vertex_id: int, active: bool) -> None:
        if not isinstance(active, bool):
            raise ValueError("active must be a boolean")
        vertex = self.vertex(vertex_id)
        if vertex.type not in SERVICE_VERTEX_TYPES:
            raise ValueError("only fuel stations and nitro pickups are services")
        self._vertices[vertex_id] = replace(vertex, active=active)

    def checkpoints(self) -> tuple[Vertex, ...]:
        result: list[Vertex] = []
        for vertex in self._vertices.values():
            if vertex.type is VertexType.CHECKPOINT:
                index = 0
                while (
                    index < len(result)
                    and result[index].checkpoint_order < vertex.checkpoint_order
                ):
                    index += 1
                if (
                    index < len(result)
                    and result[index].checkpoint_order == vertex.checkpoint_order
                ):
                    raise ValueError(
                        f"duplicate checkpoint order {vertex.checkpoint_order}"
                    )
                result.insert(index, vertex)
        return tuple(result)

    def traversable_arcs(self) -> Iterator[Arc]:
        for vertex_id in self.vertex_ids():
            yield from self.neighbors(vertex_id)

