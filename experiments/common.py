"""Deterministic inputs and independent correctness helpers."""

from __future__ import annotations

from collections import deque
from random import Random

from algorithms.selection import SelectionItem
from models.championship import ChampionshipStanding
from models.graph import Edge, TrackGraph, Vertex, VertexType


def make_graph(vertex_count: int, edge_factor: int, seed: int) -> TrackGraph:
    """Create a connected directed geometric graph with exactly O(V) edges."""
    if vertex_count < 2 or edge_factor < 1:
        raise ValueError("graph requires at least two vertices and edge_factor >= 1")
    rng = Random(seed)
    graph = TrackGraph()
    for vertex_id in range(vertex_count):
        graph.add_vertex(
            Vertex(vertex_id, float(vertex_id), float((vertex_id * 17) % 23), VertexType.INTERSECTION)
        )
    pairs: set[tuple[int, int]] = set()
    for vertex_id in range(vertex_count - 1):
        pairs.add((vertex_id, vertex_id + 1))
    target_edges = min(vertex_count * edge_factor, vertex_count * (vertex_count - 1))
    while len(pairs) < target_edges:
        start = rng.randrange(vertex_count)
        end = rng.randrange(vertex_count)
        if start != end:
            pairs.add((start, end))
    ordered_pairs = list(pairs)
    ordered_pairs.sort()
    for edge_id, (start, end) in enumerate(ordered_pairs):
        a = graph.vertex(start)
        b = graph.vertex(end)
        straight = ((a.x - b.x) ** 2 + (a.y - b.y) ** 2) ** 0.5
        distance = straight + 1.0 + rng.random() * 5.0
        graph.add_edge(
            Edge(
                edge_id,
                start,
                end,
                distance,
                distance / (6.0 + rng.random() * 4.0),
                0.5 + distance / 25.0,
                1 + rng.randrange(5),
                directed=True,
                obstacle_penalty=float(rng.randrange(4)),
            )
        )
    return graph


def independent_min_edges(graph: TrackGraph, source: int) -> dict[int, int]:
    distances = {source: 0}
    queue: deque[int] = deque([source])
    while queue:
        current = queue.popleft()
        for arc in graph.neighbors(current):
            if arc.to_id not in distances:
                distances[arc.to_id] = distances[current] + 1
                queue.append(arc.to_id)
    return distances


def independent_directed_cycle(graph: TrackGraph) -> bool:
    """Kahn-style cycle oracle, independent of production DFS recursion."""
    indegree = {vertex_id: 0 for vertex_id in graph.vertex_ids()}
    for vertex_id in graph.vertex_ids():
        for arc in graph.neighbors(vertex_id):
            indegree[arc.to_id] += 1
    queue: deque[int] = deque(
        vertex_id for vertex_id, degree in indegree.items() if degree == 0
    )
    removed = 0
    while queue:
        current = queue.popleft()
        removed += 1
        for arc in graph.neighbors(current):
            indegree[arc.to_id] -= 1
            if indegree[arc.to_id] == 0:
                queue.append(arc.to_id)
    return removed != graph.vertex_count


def exhaustive_benefit(items: tuple[SelectionItem, ...], capacity: int) -> int:
    best = 0
    for mask in range(1 << len(items)):
        cost = 0
        benefit = 0
        for index, item in enumerate(items):
            if mask & (1 << index):
                cost += item.cost
                benefit += item.benefit
        if cost <= capacity and benefit > best:
            best = benefit
    return best


def make_standings(size: int, pattern: str, seed: int) -> tuple[ChampionshipStanding, ...]:
    rng = Random(seed)
    records = [
        ChampionshipStanding(
            racer_id=index,
            racer_name=f"R{index}",
            points=rng.randrange(0, 251),
            wins=rng.randrange(0, 9),
            sum_finish_positions=rng.randrange(3, 101),
            best_fastest_lap=float(rng.randrange(45, 121)),
            races_entered=3,
        )
        for index in range(size)
    ]
    if pattern == "duplicate-heavy":
        records = [
            ChampionshipStanding(
                record.racer_id,
                record.racer_name,
                (record.racer_id % 4) * 10,
                record.racer_id % 2,
                20,
                60.0,
                3,
            )
            for record in records
        ]
    return tuple(records)
