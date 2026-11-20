"""Manual Kruskal minimum spanning tree/forest with union-find."""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite

from algorithms.heap import BinaryMinHeap
from algorithms.common import TraceSink, TraceStep


@dataclass(frozen=True, slots=True)
class CandidateRoad:
    id: int
    from_id: int
    to_id: int
    weight: float

    def __post_init__(self) -> None:
        for name, value in (("id", self.id), ("from_id", self.from_id), ("to_id", self.to_id)):
            if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                raise ValueError(f"{name} must be a non-negative integer")
        if self.from_id == self.to_id:
            raise ValueError("candidate roads may not be self-loops")
        if (
            isinstance(self.weight, bool)
            or not isinstance(self.weight, (int, float))
            or not isfinite(float(self.weight))
            or self.weight < 0
        ):
            raise ValueError("weight must be finite and non-negative")


@dataclass(frozen=True, slots=True)
class MSTResult:
    connected: bool
    edges: tuple[CandidateRoad, ...]
    total_weight: float
    component_count: int
    examined_edges: int


class _UnionFind:
    def __init__(self, vertex_ids: tuple[int, ...]) -> None:
        self.parent = {vertex_id: vertex_id for vertex_id in vertex_ids}
        self.rank = {vertex_id: 0 for vertex_id in vertex_ids}
        self.components = len(vertex_ids)

    def find(self, vertex_id: int) -> int:
        root = vertex_id
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[vertex_id] != vertex_id:
            parent = self.parent[vertex_id]
            self.parent[vertex_id] = root
            vertex_id = parent
        return root

    def union(self, left: int, right: int) -> bool:
        left_root = self.find(left)
        right_root = self.find(right)
        if left_root == right_root:
            return False
        if self.rank[left_root] < self.rank[right_root] or (
            self.rank[left_root] == self.rank[right_root] and left_root > right_root
        ):
            left_root, right_root = right_root, left_root
        self.parent[right_root] = left_root
        if self.rank[left_root] == self.rank[right_root]:
            self.rank[left_root] += 1
        self.components -= 1
        return True


def _road_heap(roads: tuple[CandidateRoad, ...]) -> BinaryMinHeap[CandidateRoad]:
    heap: BinaryMinHeap[CandidateRoad] = BinaryMinHeap()
    seen_ids: set[int] = set()
    for road in roads:
        if not isinstance(road, CandidateRoad):
            raise ValueError("roads must contain CandidateRoad records")
        if road.id in seen_ids:
            raise ValueError(f"duplicate candidate road id {road.id}")
        seen_ids.add(road.id)
        heap.push((road.weight, road.id), road)
    return heap


def kruskal_mst(
    vertex_ids: tuple[int, ...],
    roads: tuple[CandidateRoad, ...],
    *,
    trace: TraceSink | None = None,
) -> MSTResult:
    """Return an MST when connected, otherwise an explicit minimum forest.

    Time is ``O(E log E)`` using the project's custom binary heap plus
    near-linear union-find operations. Space is ``O(V+E)``. Circuit
    construction rejects ``connected=False``.
    """
    if not vertex_ids:
        raise ValueError("at least one vertex is required")
    if len(set(vertex_ids)) != len(vertex_ids):
        raise ValueError("vertex IDs must be unique")
    known = set(vertex_ids)
    road_heap = _road_heap(roads)
    for road in roads:
        if road.from_id not in known or road.to_id not in known:
            raise ValueError("candidate road endpoint is not in vertex_ids")
    union_find = _UnionFind(vertex_ids)
    selected: list[CandidateRoad] = []
    examined = 0
    while road_heap:
        _key, road = road_heap.pop()
        examined += 1
        accepted = union_find.union(road.from_id, road.to_id)
        if accepted:
            selected.append(road)
        if trace is not None:
            trace.record(
                TraceStep(
                    "kruskal",
                    "accept" if accepted else "reject_cycle",
                    vertex_id=road.from_id,
                    neighbor_id=road.to_id,
                    edge_id=road.id,
                    frontier=tuple(edge.id for edge in selected),
                    value=float(road.weight),
                )
            )
        if len(selected) == len(vertex_ids) - 1:
            break
    return MSTResult(
        connected=union_find.components == 1,
        edges=tuple(selected),
        total_weight=sum(road.weight for road in selected),
        component_count=union_find.components,
        examined_edges=examined,
    )

