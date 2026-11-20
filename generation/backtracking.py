"""Seeded bounded backtracking for circuit role placement."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from random import Random

from models.graph import TrackGraph, VertexType
from algorithms.common import TraceSink, TraceStep


@dataclass(frozen=True, slots=True)
class PlacementRequest:
    key: str
    vertex_type: VertexType
    allowed_vertex_ids: tuple[int, ...]
    checkpoint_order: int | None = None
    min_degree: int = 0
    max_degree: int | None = None

    def __post_init__(self) -> None:
        if not self.key:
            raise ValueError("placement key may not be empty")
        if not self.allowed_vertex_ids:
            raise ValueError("placement request needs at least one allowed vertex")
        if len(set(self.allowed_vertex_ids)) != len(self.allowed_vertex_ids):
            raise ValueError("allowed vertex IDs must be unique")
        if self.vertex_type is VertexType.CHECKPOINT:
            if self.checkpoint_order is None or self.checkpoint_order < 1:
                raise ValueError("checkpoint placement requires positive order")
        elif self.checkpoint_order is not None:
            raise ValueError("only checkpoint placement may have an order")
        if self.min_degree < 0 or (
            self.max_degree is not None and self.max_degree < self.min_degree
        ):
            raise ValueError("invalid placement degree bounds")


@dataclass(frozen=True, slots=True)
class SpacingRule:
    vertex_type: VertexType
    minimum_hops: int

    def __post_init__(self) -> None:
        if self.minimum_hops < 1:
            raise ValueError("minimum_hops must be positive")


@dataclass(frozen=True, slots=True)
class PlacementAssignment:
    key: str
    vertex_id: int
    vertex_type: VertexType
    checkpoint_order: int | None


@dataclass(frozen=True, slots=True)
class BacktrackingResult:
    success: bool
    assignments: tuple[PlacementAssignment, ...]
    explored_nodes: int
    pruned_branches: int
    seed: int
    attempts: int
    failure_reason: str | None = None


def place_roles(
    graph: TrackGraph,
    requests: tuple[PlacementRequest, ...],
    *,
    spacing_rules: tuple[SpacingRule, ...] = (),
    seed: int,
    max_nodes: int = 50_000,
    trace: TraceSink | None = None,
) -> BacktrackingResult:
    """Place roles with uniqueness, degree, spacing, and forward-check pruning.

    Worst-case behavior is exponential in request count. Pruning is safe:
    already-used vertices cannot be reused; degree and spacing violations can
    never be repaired by later assignments; and a remaining-domain union
    smaller than the remaining request count proves the branch impossible.
    """
    if max_nodes < 1:
        raise ValueError("max_nodes must be positive")
    if len({request.key for request in requests}) != len(requests):
        raise ValueError("placement request keys must be unique")
    for request in requests:
        for vertex_id in request.allowed_vertex_ids:
            graph.vertex(vertex_id)
    spacing = {rule.vertex_type: rule.minimum_hops for rule in spacing_rules}
    random = Random(seed)
    domains: dict[str, list[int]] = {}
    for request in requests:
        domain = list(request.allowed_vertex_ids)
        random.shuffle(domain)
        domains[request.key] = domain

    assignments: list[PlacementAssignment] = []
    used: set[int] = set()
    explored = 0
    pruned = 0
    limit_hit = False

    def valid(request: PlacementRequest, vertex_id: int) -> bool:
        nonlocal pruned
        if vertex_id in used:
            pruned += 1
            return False
        degree = len(graph.incident_edge_ids(vertex_id))
        if degree < request.min_degree or (
            request.max_degree is not None and degree > request.max_degree
        ):
            pruned += 1
            return False
        minimum_hops = spacing.get(request.vertex_type)
        if minimum_hops is not None:
            for assignment in assignments:
                if assignment.vertex_type is request.vertex_type and _hop_distance(
                    graph, vertex_id, assignment.vertex_id, minimum_hops
                ) < minimum_hops:
                    pruned += 1
                    return False
        return True

    def forward_possible(next_index: int) -> bool:
        nonlocal pruned
        available: set[int] = set()
        for request in requests[next_index:]:
            available.update(
                vertex_id
                for vertex_id in domains[request.key]
                if vertex_id not in used
            )
        if len(available) < len(requests) - next_index:
            pruned += 1
            return False
        return True

    def search(index: int) -> bool:
        nonlocal explored, limit_hit
        if index == len(requests):
            return True
        if explored >= max_nodes:
            limit_hit = True
            return False
        request = requests[index]
        for vertex_id in domains[request.key]:
            if explored >= max_nodes:
                limit_hit = True
                return False
            explored += 1
            if trace is not None:
                trace.record(
                    TraceStep(
                        "backtracking",
                        "try",
                        vertex_id=vertex_id,
                        value=float(index),
                    )
                )
            if not valid(request, vertex_id):
                if trace is not None:
                    trace.record(
                        TraceStep("backtracking", "prune", vertex_id=vertex_id)
                    )
                continue
            assignment = PlacementAssignment(
                request.key,
                vertex_id,
                request.vertex_type,
                request.checkpoint_order,
            )
            assignments.append(assignment)
            used.add(vertex_id)
            if trace is not None:
                trace.record(
                    TraceStep(
                        "backtracking",
                        "place",
                        vertex_id=vertex_id,
                        frontier=tuple(item.vertex_id for item in assignments),
                    )
                )
            if forward_possible(index + 1) and search(index + 1):
                return True
            used.remove(vertex_id)
            assignments.pop()
            if trace is not None:
                trace.record(
                    TraceStep(
                        "backtracking",
                        "backtrack",
                        vertex_id=vertex_id,
                        frontier=tuple(item.vertex_id for item in assignments),
                    )
                )
        return False

    success = search(0)
    return BacktrackingResult(
        success=success,
        assignments=tuple(assignments) if success else (),
        explored_nodes=explored,
        pruned_branches=pruned,
        seed=seed,
        attempts=1,
        failure_reason=(
            None
            if success
            else "node limit reached" if limit_hit else "placement constraints are unsatisfiable"
        ),
    )


def place_roles_with_retries(
    graph: TrackGraph,
    requests: tuple[PlacementRequest, ...],
    *,
    spacing_rules: tuple[SpacingRule, ...] = (),
    base_seed: int,
    max_retries: int = 100,
    max_nodes_per_attempt: int = 50_000,
) -> BacktrackingResult:
    if max_retries < 1:
        raise ValueError("max_retries must be positive")
    explored = 0
    pruned = 0
    last: BacktrackingResult | None = None
    for attempt in range(max_retries):
        result = place_roles(
            graph,
            requests,
            spacing_rules=spacing_rules,
            seed=base_seed + attempt,
            max_nodes=max_nodes_per_attempt,
        )
        explored += result.explored_nodes
        pruned += result.pruned_branches
        last = result
        if result.success:
            return BacktrackingResult(
                True,
                result.assignments,
                explored,
                pruned,
                result.seed,
                attempt + 1,
            )
    assert last is not None
    return BacktrackingResult(
        False,
        (),
        explored,
        pruned,
        last.seed,
        max_retries,
        last.failure_reason,
    )


def _hop_distance(
    graph: TrackGraph, source_id: int, target_id: int, stop_at: int
) -> int:
    queue: deque[tuple[int, int]] = deque([(source_id, 0)])
    visited = {source_id}
    while queue:
        current, distance = queue.popleft()
        if current == target_id:
            return distance
        if distance + 1 >= stop_at:
            continue
        for neighbor in graph.weak_neighbors(current):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append((neighbor, distance + 1))
    return stop_at

