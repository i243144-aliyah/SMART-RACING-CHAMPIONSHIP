"""Shared result, counter, and trace records for graph algorithms."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol


@dataclass(frozen=True, slots=True)
class TraceStep:
    algorithm: str
    action: str
    vertex_id: int | None = None
    neighbor_id: int | None = None
    edge_id: int | None = None
    frontier: tuple[int, ...] = ()
    value: float | None = None


class TraceSink(Protocol):
    def record(self, step: TraceStep) -> None: ...


@dataclass(slots=True)
class TraceCollector:
    steps: list[TraceStep] = field(default_factory=list)

    def record(self, step: TraceStep) -> None:
        self.steps.append(step)

    def snapshot(self) -> tuple[TraceStep, ...]:
        return tuple(self.steps)


def trace_snapshot(trace: TraceSink | None) -> tuple[TraceStep, ...]:
    if isinstance(trace, TraceCollector):
        return trace.snapshot()
    return ()


@dataclass(slots=True)
class AlgorithmCounters:
    visited_vertices: int = 0
    examined_edges: int = 0
    expanded_vertices: int = 0
    relaxed_edges: int = 0
    heap_pushes: int = 0
    heap_pops: int = 0
    reopened_vertices: int = 0
    max_frontier: int = 0

    @property
    def heap_operations(self) -> int:
        return self.heap_pushes + self.heap_pops

    def add(self, other: AlgorithmCounters) -> None:
        self.visited_vertices += other.visited_vertices
        self.examined_edges += other.examined_edges
        self.expanded_vertices += other.expanded_vertices
        self.relaxed_edges += other.relaxed_edges
        self.heap_pushes += other.heap_pushes
        self.heap_pops += other.heap_pops
        self.reopened_vertices += other.reopened_vertices
        self.max_frontier = max(self.max_frontier, other.max_frontier)

    def copy(self) -> AlgorithmCounters:
        return AlgorithmCounters(
            visited_vertices=self.visited_vertices,
            examined_edges=self.examined_edges,
            expanded_vertices=self.expanded_vertices,
            relaxed_edges=self.relaxed_edges,
            heap_pushes=self.heap_pushes,
            heap_pops=self.heap_pops,
            reopened_vertices=self.reopened_vertices,
            max_frontier=self.max_frontier,
        )


@dataclass(frozen=True, slots=True)
class UnweightedSearchResult:
    source_id: int
    target_id: int | None
    found: bool
    path: tuple[int, ...]
    reachable_vertices: tuple[int, ...]
    counters: AlgorithmCounters
    trace: tuple[TraceStep, ...] = ()


@dataclass(frozen=True, slots=True)
class DFSAnalysisResult:
    start_id: int
    finish_id: int | None
    traversal: tuple[int, ...]
    components: tuple[tuple[int, ...], ...]
    has_cycle: bool
    dead_ends: tuple[int, ...]
    main_path: tuple[int, ...]
    alternative_paths: tuple[tuple[int, ...], ...]
    alternatives_truncated: bool
    counters: AlgorithmCounters
    trace: tuple[TraceStep, ...] = ()


@dataclass(frozen=True, slots=True)
class WeightedPathResult:
    algorithm: str
    source_id: int
    target_id: int
    found: bool
    path: tuple[int, ...]
    edge_ids: tuple[int, ...]
    scalar_cost: float
    distance: float
    estimated_time: float
    fuel: float
    counters: AlgorithmCounters
    trace: tuple[TraceStep, ...] = ()

