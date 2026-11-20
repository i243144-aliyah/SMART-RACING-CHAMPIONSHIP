"""The five required studies, all calling authoritative implementations."""

from __future__ import annotations

from dataclasses import dataclass
from random import Random
from typing import Any

from algorithms.bfs import bfs
from algorithms.dfs import analyze_dfs
from algorithms.dp import knapsack_01
from algorithms.greedy import greedy_select
from algorithms.selection import SelectionItem
from algorithms.shortest_paths import a_star, dijkstra
from algorithms.sorting import heap_sort, merge_sort, quick_sort
from algorithms.top_k import top_k
from engine.championship import compare_championship_standings
from engine.events import EventEngine, EventQueue
from experiments.common import (
    exhaustive_benefit,
    independent_directed_cycle,
    independent_min_edges,
    make_graph,
    make_standings,
)
from experiments.harness import BenchmarkConfig, benchmark
from generation.builder import build_all_predefined_circuits
from models.costs import CostModel, CostPreset
from models.events import Event, EventType
from models.graph import Edge, TrackGraph, Vertex, VertexType


Row = dict[str, Any]


@dataclass(frozen=True, slots=True)
class Study:
    number: int
    title: str
    rows: tuple[Row, ...]
    objective: str
    procedure: str
    metrics: str
    interpretation: str
    limitations: str
    conclusion: str


def _profile_sizes(profile: str, standard: tuple[int, ...], quick: tuple[int, ...]) -> tuple[int, ...]:
    return quick if profile == "quick" else standard


def experiment_1(config: BenchmarkConfig, profile: str) -> Study:
    rows: list[Row] = []
    sizes = _profile_sizes(profile, (50, 100, 200, 400), (12, 24))
    for size in sizes:
        for density, factor in (("sparse", 2), ("denser", 8)):
            graph = make_graph(size, factor, config.seed + size * 10 + factor)
            oracle = independent_min_edges(graph, 0)
            expected_reachable = set(oracle)
            check_bfs = bfs(graph, 0, size - 1)
            check_dfs = analyze_dfs(graph, 0)
            if set(check_bfs.reachable_vertices) != expected_reachable:
                raise AssertionError("BFS reachability disagrees with independent oracle")
            if check_bfs.path and len(check_bfs.path) - 1 != oracle[size - 1]:
                raise AssertionError("BFS path is not minimum-edge")
            if (
                set(check_dfs.traversal) != expected_reachable
                or len(check_dfs.components) != 1
                or check_dfs.has_cycle != independent_directed_cycle(graph)
            ):
                raise AssertionError("DFS traversal/component result is incorrect")
            for algorithm, operation in (
                ("BFS", lambda graph: bfs(graph, 0, size - 1)),
                ("DFS", lambda graph: analyze_dfs(graph, 0)),
            ):
                for sample in benchmark(operation, config, setup=lambda graph=graph: graph):
                    result = sample.result
                    rows.append({
                        "experiment": 1, "algorithm": algorithm, "case": density,
                        "input_size": size, "vertices": graph.vertex_count,
                        "edges": graph.edge_count, "run": sample.run,
                        "runtime_ns": sample.runtime_ns,
                        "visited_vertices": result.counters.visited_vertices,
                        "examined_edges": result.counters.examined_edges,
                        "correct": True,
                    })
    return Study(1, "BFS and DFS", tuple(rows),
        "Compare traversal work and runtime as V and E grow in sparse and denser connected graphs.",
        "Generate one fixed directed instance per size/density; verify BFS with an independent queue oracle and DFS reachability/components, then warm up once and time each traversal five times.",
        "Runtime, V, E, visited vertices, and examined edges.",
        "Interpret runtime alongside examined edges; both traversals have O(V+E) traversal complexity. DFS cycle/component analysis adds further linear passes.",
        "Synthetic graphs are connected and use edge factors 2 and 8; timings do not establish asymptotic complexity and include result allocation.",
        "Correctness is checked separately; raw counters allow measured growth to be compared with O(V+E).")


def experiment_2(config: BenchmarkConfig, profile: str) -> Study:
    rows: list[Row] = []
    cases: list[tuple[str, TrackGraph, int, int]] = []
    for size in _profile_sizes(profile, (50, 100, 200), (16, 32)):
        cases.append((f"synthetic-{size}", make_graph(size, 5, config.seed + size), 0, size - 1))
    for circuit in build_all_predefined_circuits():
        cases.append((circuit.name, circuit.graph, circuit.start_vertex_id, circuit.finish_vertex_id))
    presets = tuple(CostPreset) if profile == "standard" else (CostPreset.BALANCED, CostPreset.SPEED)
    for case_name, graph, source, target in cases:
        for preset in presets:
            model = CostModel.from_preset(preset)
            checked_dijkstra = dijkstra(graph, source, target, model)
            checked_astar = a_star(graph, source, target, model)
            if checked_dijkstra.found != checked_astar.found or abs(checked_dijkstra.scalar_cost - checked_astar.scalar_cost) > 1e-9:
                raise AssertionError("Dijkstra and A* optimal costs differ")
            for name, operation in (
                ("Dijkstra", lambda state: dijkstra(state[0], source, target, state[1])),
                ("A*", lambda state: a_star(state[0], source, target, state[1])),
            ):
                for sample in benchmark(operation, config, setup=lambda graph=graph, model=model: (graph, model)):
                    result = sample.result
                    rows.append({
                        "experiment": 2, "algorithm": name, "case": case_name,
                        "preset": preset.value, "input_size": graph.vertex_count,
                        "vertices": graph.vertex_count, "edges": graph.edge_count,
                        "run": sample.run, "runtime_ns": sample.runtime_ns,
                        "expanded_vertices": result.counters.expanded_vertices,
                        "relaxed_edges": result.counters.relaxed_edges,
                        "heap_operations": result.counters.heap_operations,
                        "optimal_cost": result.scalar_cost, "correct": True,
                    })
    fewer = sum(1 for row in rows if row["algorithm"] == "A*" and row["expanded_vertices"] < next(other["expanded_vertices"] for other in rows if other["algorithm"] == "Dijkstra" and other["case"] == row["case"] and other["preset"] == row["preset"] and other["run"] == row["run"]))
    return Study(2, "Dijkstra and A*", tuple(rows),
        "Compare two optimal weighted searches across generated sizes, shipped circuits, and route-cost presets.",
        "Reuse identical graph/model instances, verify equal costs before timing, warm up once, then time each search. Synthetic vertex i is at (i, 17i mod 23); distance is endpoint Euclidean distance plus a seeded value in [1,6), base time is distance divided by a seeded speed in [6,10), fuel is 0.5+distance/25, difficulty is 1..5, and obstacle penalty is 0..3. Shipped-circuit coordinates/costs come unchanged from their authoritative templates. The four CostPreset weight vectors and shared references are those recorded in DEC-001/DEC-002.",
        "Runtime, expanded vertices, relaxed edges, heap operations, and final normalized scalar cost.",
        f"A* expanded fewer vertices in {fewer} measured run rows; equal or greater expansion is retained rather than filtered. Both algorithms use the same cost model.",
        "Circuit start-to-finish legs are small; the admissible heuristic may fall back toward zero, and Python runtime noise can dominate small instances.",
        "All compared costs matched under the documented consistent heuristic conditions.")


def _selection_cases(config: BenchmarkConfig, profile: str) -> tuple[tuple[str, tuple[SelectionItem, ...], int], ...]:
    fixed = (
        ("supplied", (SelectionItem(1, 6, 30, "A"), SelectionItem(2, 5, 24, "B"), SelectionItem(3, 5, 24, "C")), 10),
        ("counterexample-2", (SelectionItem(1, 4, 20), SelectionItem(2, 3, 14), SelectionItem(3, 3, 14)), 6),
        ("counterexample-3", (SelectionItem(1, 5, 30), SelectionItem(2, 4, 23), SelectionItem(3, 4, 23)), 8),
    )
    generated: list[tuple[str, tuple[SelectionItem, ...], int]] = []
    for count in _profile_sizes(profile, (8, 16, 32, 64), (6, 10)):
        rng = Random(config.seed + count)
        items = tuple(SelectionItem(index, rng.randrange(0, 11), rng.randrange(0, 41)) for index in range(count))
        generated.append((f"generated-{count}", items, max(10, count * 2)))
    return fixed + tuple(generated)


def experiment_3(config: BenchmarkConfig, profile: str) -> Study:
    rows: list[Row] = []
    strict_losses = 0
    for case_name, items, budget in _selection_cases(config, profile):
        dp_check = knapsack_01(items, budget)
        greedy_check = greedy_select(items, budget)
        if len(items) <= 16 and dp_check.total_benefit != exhaustive_benefit(items, budget):
            raise AssertionError("DP differs from exhaustive search")
        if case_name.startswith("counterexample") or case_name == "supplied":
            if greedy_check.total_benefit >= dp_check.total_benefit:
                raise AssertionError("required greedy counterexample is not strict")
            strict_losses += 1
        for name, operation in (("DP", lambda state: knapsack_01(*state)), ("Greedy", lambda state: greedy_select(*state))):
            for sample in benchmark(operation, config, setup=lambda items=items, budget=budget: (items, budget)):
                result = sample.result
                rows.append({
                    "experiment": 3, "algorithm": name, "case": case_name,
                    "input_size": len(items), "items": len(items), "budget": budget,
                    "run": sample.run, "runtime_ns": sample.runtime_ns,
                    "selected_items": "|".join(str(item.id) for item in result.selected_items),
                    "total_cost": result.total_cost, "total_benefit": result.total_benefit,
                    "dp_states": result.state_count if name == "DP" else "",
                    "correct": True,
                })
    return Study(3, "Dynamic programming and Greedy", tuple(rows),
        "Measure exact 0/1 Knapsack against deterministic ratio-greedy over varying item counts and budgets.",
        "Use the supplied 30-versus-48 case, two additional strict counterexamples, and seeded instances. Verify DP exhaustively for every instance with at most 16 items before timing.",
        "Runtime, selected IDs, total cost/benefit, and DP state count.",
        f"All {strict_losses} designated cases show greedy strictly below DP. DP states equal (items+1)(budget+1), while greedy is a heuristic.",
        "The budget is the documented scalar pickup-planning budget, not fuel, time, and nitro combined; exhaustive verification is deliberately limited by 2^n growth.",
        "DP matched exhaustive search on all small cases and greedy remained feasible and deterministic.")


def _events(count: int, seed: int) -> tuple[Event, ...]:
    rng = Random(seed)
    types = tuple(EventType)
    return tuple(Event(index, types[index % len(types)], float(rng.randrange(5)), index, 0, duration=None) for index in range(count))


def _fill_queue(events: tuple[Event, ...], cancel_stride: int | None = None) -> EventQueue:
    queue = EventQueue()
    for event in events:
        queue.insert(event)
    if cancel_stride is not None:
        for index in range(0, len(events), cancel_stride):
            queue.cancel(events[index].event_id)
    return queue


def _drain(queue: EventQueue) -> tuple[tuple[float, int, int], ...]:
    keys: list[tuple[float, int, int]] = []
    while True:
        try:
            keys.append(queue.extract().key)
        except IndexError:
            break
    return tuple(keys)


def _verify_expiration() -> None:
    graph = TrackGraph()
    graph.add_vertex(Vertex(0, 0, 0, VertexType.INTERSECTION))
    graph.add_vertex(Vertex(1, 1, 0, VertexType.INTERSECTION))
    graph.add_edge(Edge(0, 0, 1, 1, 1, 1, 1))
    engine = EventEngine(graph)
    engine.schedule(1, EventType.OIL_SPILL, 0.0, 0, duration=1.0, magnitude=2.0)
    first = engine.process_next_batch(up_to_time=0.0)
    second = engine.process_next_batch(up_to_time=1.0)
    if first is None or second is None or not second.events[0].is_expiration:
        raise AssertionError("event expiry was not scheduled and processed")


def experiment_4(config: BenchmarkConfig, profile: str) -> Study:
    rows: list[Row] = []
    _verify_expiration()
    for count in _profile_sizes(profile, (100, 500, 1000, 5000), (20, 100)):
        events = _events(count, config.seed + count)
        expected = tuple(event.key for event in events)
        expected = tuple(sorted(expected))
        if _drain(_fill_queue(events)) != expected:
            raise AssertionError("event queue order differs from required key")
        cancelled_ids = {events[index].event_id for index in range(0, count, 10)}
        cancelled_expected = tuple(key for event, key in zip(events, (event.key for event in events)) if event.event_id not in cancelled_ids)
        cancelled_expected = tuple(sorted(cancelled_expected))
        if _drain(_fill_queue(events, 10)) != cancelled_expected:
            raise AssertionError("lazy cancellation changed live ordering")
        for phase, operation, setup, live_count in (
            ("insertion", lambda event_list: _fill_queue(event_list), lambda events=events: events, count),
            ("extraction", _drain, lambda events=events: _fill_queue(events), count),
            ("cancelled-extraction", _drain, lambda events=events: _fill_queue(events, 10), count - len(cancelled_ids)),
        ):
            for sample in benchmark(operation, config, setup=setup):
                rows.append({
                    "experiment": 4, "algorithm": "EventQueue", "case": phase,
                    "input_size": count, "event_count": count, "run": sample.run,
                    "runtime_ns": sample.runtime_ns, "heap_operations": count,
                    "live_extractions": live_count, "correct": True,
                })
    return Study(4, "Event priority queue", tuple(rows),
        "Measure custom-heap insertion/extraction and validate deterministic event ordering and lifecycle behavior.",
        "Create fixed equal-time/priority-rich event sets. Insertion includes constructing and filling a new queue; extraction setup pre-fills outside timing. Verify key order, lazy cancellation, and an explicit EventEngine expiration before timing.",
        "Insertion/extraction runtime, scheduled count, live extractions, and logical heap operations.",
        "The custom heap push/pop operations are O(log n), so a heap-only fill or drain is O(n log n). EventQueue insertion also performs a linear duplicate-sequence validation scan, making its current wrapper insertion O(n) and a full fill O(n^2); cancelled entries are discarded lazily during extraction.",
        "Logical operation counts are reported, not internal comparison/swap counters. Object allocation and EventQueue validation are included in insertion; queue prefill is excluded from extraction. This study exposes the wrapper validation cost rather than claiming it is heap cost.",
        "Timestamp/priority/sequence ordering, cancellation, and expiration checks passed before measurements.")


def experiment_5(config: BenchmarkConfig, profile: str) -> Study:
    rows: list[Row] = []
    functions = (("Merge Sort", merge_sort), ("Quick Sort", quick_sort), ("Heap Sort", heap_sort))
    for size in _profile_sizes(profile, (100, 500, 1000, 2500), (20, 80)):
        base = make_standings(size, "random", config.seed + size)
        ordered = merge_sort(base, compare_championship_standings).items
        patterns = {
            "random": base,
            "sorted": ordered,
            "reverse": tuple(reversed(ordered)),
            "duplicate-heavy": make_standings(size, "duplicate-heavy", config.seed + size),
        }
        for pattern, values in patterns.items():
            oracle = merge_sort(values, compare_championship_standings).items
            for name, function in functions:
                checked = function(values, compare_championship_standings)
                if checked.items != oracle:
                    raise AssertionError(f"{name} ranking differs")
                for sample in benchmark(lambda data, function=function: function(data, compare_championship_standings), config, setup=lambda values=values: values):
                    rows.append({
                        "experiment": 5, "algorithm": name, "case": pattern,
                        "input_size": size, "records": size, "k": "",
                        "run": sample.run, "runtime_ns": sample.runtime_ns,
                        "comparisons": sample.result.comparisons, "correct": True,
                    })
            for k in (min(5, size), max(1, size * 9 // 10)):
                checked_top = top_k(values, k, compare_championship_standings)
                if checked_top.items != oracle[:k]:
                    raise AssertionError("top-k differs from complete ranking")
                for sample in benchmark(lambda data: top_k(data[0], data[1], compare_championship_standings), config, setup=lambda values=values, k=k: (values, k)):
                    rows.append({
                        "experiment": 5, "algorithm": "Top-k heap", "case": pattern,
                        "input_size": size, "records": size, "k": k,
                        "run": sample.run, "runtime_ns": sample.runtime_ns,
                        "comparisons": sample.result.comparisons, "correct": True,
                    })
    return Study(5, "Sorting and top-k", tuple(rows),
        "Compare all three manual championship sorts and size-k heap retrieval on four input orders.",
        "Generate fixed total-comparator records, derive sorted/reverse/duplicate-heavy forms outside timing, verify all full rankings against Merge Sort and top-k against its prefix, then measure identical inputs.",
        "Runtime and comparator counts by n, input pattern, algorithm, and k (5 or about 0.9n).",
        "Merge/Heap have O(n log n) worst-case time; Quick Sort is average O(n log n), worst O(n^2); top-k is O(n log k), so its advantage depends on k.",
        "Python allocation and function-call costs are included; generated standings are synthetic, and a total ID tie-break means records are not comparator-equal even in duplicate-heavy data.",
        "Every sort and top-k result agreed with the common championship comparator ranking.")


def run_all(config: BenchmarkConfig, profile: str = "standard") -> tuple[Study, ...]:
    if profile not in {"standard", "quick"}:
        raise ValueError("profile must be standard or quick")
    return (
        experiment_1(config, profile), experiment_2(config, profile),
        experiment_3(config, profile), experiment_4(config, profile),
        experiment_5(config, profile),
    )
