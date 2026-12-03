"""Bounded Algorithm Lab playback using production algorithm implementations."""

from __future__ import annotations

from dataclasses import dataclass

from algorithms.bfs import bfs
from algorithms.common import TraceCollector, TraceStep
from algorithms.dfs import analyze_dfs
from algorithms.dp import knapsack_01
from algorithms.greedy import greedy_select
from algorithms.mst import CandidateRoad, kruskal_mst
from algorithms.selection import SelectionItem
from algorithms.shortest_paths import a_star, dijkstra
from algorithms.sorting import heap_sort, merge_sort, quick_sort
from data.tracks import load_predefined_circuits
from engine.championship import compare_championship_standings
from engine.events import EventQueue
from generation.backtracking import PlacementRequest, place_roles
from models.championship import ChampionshipStanding
from models.circuit import Circuit
from models.costs import CostModel, CostPreset
from models.events import EventType
from models.graph import VertexType


MAX_TRACE_STEPS = 240


@dataclass(frozen=True, slots=True)
class LabAlgorithm:
    name: str
    group: str
    implementation: object


LAB_ALGORITHMS: tuple[LabAlgorithm, ...] = (
    LabAlgorithm("BFS", "Graph exploration", bfs),
    LabAlgorithm("DFS", "Graph exploration", analyze_dfs),
    LabAlgorithm("Dijkstra", "Route optimization", dijkstra),
    LabAlgorithm("A*", "Route optimization", a_star),
    LabAlgorithm("0/1 Knapsack DP", "Resources", knapsack_01),
    LabAlgorithm("Greedy ratio", "Resources", greedy_select),
    LabAlgorithm("Backtracking", "Circuit construction", place_roles),
    LabAlgorithm("Kruskal MST", "Circuit construction", kruskal_mst),
    LabAlgorithm("Event min-heap", "Dynamic track", EventQueue),
    LabAlgorithm("Merge Sort", "Championship", merge_sort),
    LabAlgorithm("Quick Sort", "Championship", quick_sort),
    LabAlgorithm("Heap Sort", "Championship", heap_sort),
)


@dataclass(frozen=True, slots=True)
class LabRun:
    frames: tuple[str, ...]
    counters: tuple[tuple[str, int], ...]
    result: str
    highlighted_vertices: tuple[int, ...] = ()
    highlighted_edges: tuple[int, ...] = ()
    steps: tuple[TraceStep, ...] = ()
    show_map: bool = False
    traced: bool = False


@dataclass(slots=True)
class FrameState:
    """What the map should show after the current replay step (read-only view)."""

    marks: dict
    explored_edges: tuple
    current_edge: int | None
    live: tuple
    description: str
    final: bool


class AlgorithmLabController:
    """Precompute bounded traces, then replay them without blocking rendering."""

    def __init__(self, circuit: Circuit | None = None) -> None:
        self.circuit = circuit or load_predefined_circuits()[0]
        self.source_id = self.circuit.start_vertex_id
        self.target_id = _final_checkpoint_id(self.circuit)
        self._pick_source_next = True
        self.pick_message = "Click a vertex to choose the source"
        self.selected_index = 0
        self.frame_index = 0
        self.playing = False
        self.speed = 2.0
        self._accumulator = 0.0
        self.run = self._execute_selected()

    @property
    def selected(self) -> LabAlgorithm:
        return LAB_ALGORITHMS[self.selected_index]

    @property
    def current_frame(self) -> str:
        return self.run.frames[self.frame_index]

    @property
    def progress(self) -> tuple[int, int]:
        return self.frame_index + 1, len(self.run.frames)

    def pick_vertex(self, vertex_id: int) -> None:
        """Choose source then target by clicking; the same algorithm is re-run."""
        if not self.run.traced:
            return
        if self._pick_source_next:
            self.source_id = vertex_id
            self._pick_source_next = False
            self.pick_message = f"Source {vertex_id}. Now click the target vertex"
            return
        self.target_id = vertex_id
        self._pick_source_next = True
        self.pick_message = f"Route {self.source_id} to {vertex_id}. Click to choose a new source"
        self.reset(recompute=True)

    def frame_state(self) -> FrameState:
        run = self.run
        if not run.traced:
            return FrameState({}, (), None, (), self.current_frame, False)
        count = min(self.frame_index + 1, len(run.steps))
        discovered: set[int] = set()
        expanded: set[int] = set()
        explored: list[int] = []
        current: int | None = None
        current_edge: int | None = None
        relaxed = 0
        for step in run.steps[:count]:
            if step.action == "discover":
                if step.neighbor_id is None:
                    discovered.add(step.vertex_id)
                else:
                    discovered.add(step.neighbor_id)
                    if step.edge_id is not None:
                        explored.append(step.edge_id)
                        current_edge = step.edge_id
            elif step.action in ("expand", "visit"):
                expanded.add(step.vertex_id)
                discovered.add(step.vertex_id)
                current = step.vertex_id
            elif step.action == "relax":
                if step.neighbor_id is not None:
                    discovered.add(step.neighbor_id)
                if step.edge_id is not None:
                    explored.append(step.edge_id)
                    current_edge = step.edge_id
                relaxed += 1
            elif step.action == "path":
                current = step.vertex_id
        final = self.frame_index >= len(run.frames) - 1
        marks: dict[int, str] = {}
        for vertex_id in discovered - expanded:
            marks[vertex_id] = "frontier"
        for vertex_id in expanded:
            marks[vertex_id] = "expanded"
        if current is not None and not final:
            marks[current] = "current"
        live = (
            ("visited", len(discovered | expanded)),
            ("expanded", len(expanded)),
            ("relaxed", relaxed),
        )
        if self.selected_index == 6:
            tries = sum(step.action == "try" for step in run.steps[:count])
            prunes = sum(step.action == "prune" for step in run.steps[:count])
            live = (("explored", tries), ("pruned", prunes))
            for step in run.steps[:count]:
                if step.action in ("try", "place"):
                    discovered.add(step.vertex_id)
                    current = step.vertex_id
                if step.action == "place":
                    expanded.add(step.vertex_id)
                if step.action == "backtrack":
                    expanded.discard(step.vertex_id)
        elif self.selected_index == 7:
            examined = sum(step.algorithm == "kruskal" for step in run.steps[:count])
            accepted = tuple(
                step.edge_id for step in run.steps[:count]
                if step.algorithm == "kruskal" and step.action == "accept" and step.edge_id is not None
            )
            explored.extend(accepted)
            latest = next((step for step in reversed(run.steps[:count]) if step.algorithm == "kruskal"), None)
            current_edge = latest.edge_id if latest is not None else None
            live = (("examined", examined), ("accepted", len(accepted)))
        marks = {}
        for vertex_id in discovered - expanded:
            marks[vertex_id] = "frontier"
        for vertex_id in expanded:
            marks[vertex_id] = "expanded"
        if current is not None and not final:
            marks[current] = "current"
        description = (
            describe_step(run.steps[count - 1]) if count and not final else self.current_frame
        )
        return FrameState(
            marks, tuple(dict.fromkeys(explored)), current_edge, live, description, final
        )

    def input_summary(self) -> tuple[str, ...]:
        if self.selected_index in (4, 5):
            lines = ["Budget 10   (cost / benefit / ratio)"]
            for item in self._items():
                ratio = "free" if item.cost == 0 else f"{item.benefit / item.cost:.1f}"
                lines.append(f"{item.label or item.id}:  cost {item.cost}   benefit {item.benefit}   ratio {ratio}")
            return tuple(lines)
        if self.selected_index in (9, 10, 11):
            return tuple(
                f"{standing.racer_name}:  {standing.points} points,  {standing.wins} wins"
                for standing in self._standings()
            )
        if self.selected_index == 8:
            return (
                "Insert: oil spill at t=1, road blockage at t=2, nitro booster at t=3",
                "Extract order is decided by the key (time, priority, sequence)",
            )
        return ()

    def select(self, delta: int) -> None:
        self.selected_index = (self.selected_index + delta) % len(LAB_ALGORITHMS)
        self.reset(recompute=True)

    def reset(self, *, recompute: bool = False) -> None:
        if recompute:
            self.run = self._execute_selected()
        self.frame_index = 0
        self.playing = False
        self._accumulator = 0.0

    def toggle_play(self) -> None:
        if self.frame_index >= len(self.run.frames) - 1:
            self.frame_index = 0
        self.playing = not self.playing

    def step(self, delta: int = 1) -> None:
        self.frame_index = max(0, min(len(self.run.frames) - 1, self.frame_index + delta))
        if self.frame_index == len(self.run.frames) - 1:
            self.playing = False

    def change_speed(self, faster: bool) -> None:
        options = (0.5, 1.0, 2.0, 4.0, 8.0)
        index = options.index(self.speed)
        index = min(len(options) - 1, index + 1) if faster else max(0, index - 1)
        self.speed = options[index]

    def update(self, seconds: float) -> None:
        if not self.playing:
            return
        self._accumulator += seconds
        interval = 1.0 / self.speed
        steps = min(8, int(self._accumulator / interval))
        if steps:
            self._accumulator -= steps * interval
            self.step(steps)

    def _execute_selected(self) -> LabRun:
        runners = (
            self._run_bfs,
            self._run_dfs,
            self._run_dijkstra,
            self._run_astar,
            self._run_dp,
            self._run_greedy,
            self._run_backtracking,
            self._run_mst,
            self._run_event_heap,
            self._run_merge,
            self._run_quick,
            self._run_heap_sort,
        )
        return runners[self.selected_index]()

    def _graph_trace_run(self, algorithm: str) -> LabRun:
        graph = self.circuit.graph
        collector = TraceCollector()
        model = CostModel.from_preset(CostPreset.BALANCED)
        if algorithm == "bfs":
            result = bfs(
                graph,
                self.source_id,
                self.target_id,
                trace=collector,
            )
            path = result.path
            edges: tuple[int, ...] = _path_edges(graph, path)
        elif algorithm == "dfs":
            result = analyze_dfs(
                graph,
                self.source_id,
                self.target_id,
                max_alternatives=5,
                trace=collector,
            )
            path = result.main_path
            edges = _path_edges(graph, path)
        else:
            function = dijkstra if algorithm == "dijkstra" else a_star
            result = function(
                graph,
                self.source_id,
                self.target_id,
                model,
                trace=collector,
            )
            path = result.path
            edges = result.edge_ids
        frames = tuple(_format_trace(step) for step in collector.snapshot()[:MAX_TRACE_STEPS])
        if len(collector.steps) > MAX_TRACE_STEPS:
            frames = (*frames, f"Trace capped at {MAX_TRACE_STEPS} steps")
        frames = frames or ("No intermediate trace steps",)
        counters = result.counters
        return LabRun(
            frames=(*frames, f"Final path: {path}"),
            counters=(
                ("visited", counters.visited_vertices),
                ("examined", counters.examined_edges),
                ("expanded", counters.expanded_vertices),
                ("relaxed", counters.relaxed_edges),
                ("heap ops", counters.heap_operations),
            ),
            result=f"found={getattr(result, 'found', bool(path))}; path vertices={len(path)}",
            highlighted_vertices=path,
            highlighted_edges=edges,
            steps=tuple(collector.snapshot()[:MAX_TRACE_STEPS]),
            show_map=True,
            traced=True,
        )

    def _run_bfs(self) -> LabRun:
        return self._graph_trace_run("bfs")

    def _run_dfs(self) -> LabRun:
        return self._graph_trace_run("dfs")

    def _run_dijkstra(self) -> LabRun:
        return self._graph_trace_run("dijkstra")

    def _run_astar(self) -> LabRun:
        return self._graph_trace_run("astar")

    @staticmethod
    def _items() -> tuple[SelectionItem, ...]:
        return (
            SelectionItem(0, 6, 30, "A"),
            SelectionItem(1, 5, 24, "B"),
            SelectionItem(2, 5, 24, "C"),
            SelectionItem(3, 0, 3, "Free"),
        )

    def _selection_run(self, dynamic: bool) -> LabRun:
        function = knapsack_01 if dynamic else greedy_select
        collector = TraceCollector()
        result = function(self._items(), 10, trace=collector)
        frames = _bounded_trace_frames(collector)
        return LabRun(
            frames=(*frames, f"Final benefit {result.total_benefit}"),
            counters=(("states/examined", result.state_count),),
            steps=tuple(collector.snapshot()[:MAX_TRACE_STEPS]),
            result=f"cost={result.total_cost}/10, benefit={result.total_benefit}",
        )

    def _run_dp(self) -> LabRun:
        return self._selection_run(True)

    def _run_greedy(self) -> LabRun:
        return self._selection_run(False)

    def _run_backtracking(self) -> LabRun:
        candidates = tuple(
            vertex.id
            for vertex in self.circuit.graph.vertices()
            if vertex.type is VertexType.INTERSECTION
        )[:8]
        requests = (
            PlacementRequest("lab_fuel", VertexType.FUEL_STATION, candidates),
            PlacementRequest("lab_nitro", VertexType.NITRO_PICKUP, candidates),
        )
        collector = TraceCollector()
        result = place_roles(
            self.circuit.graph,
            requests,
            seed=self.circuit.construction_seed,
            max_nodes=200,
            trace=collector,
        )
        frames = _bounded_trace_frames(collector)
        return LabRun(
            frames=(*frames, f"success={result.success}"),
            counters=(("explored", result.explored_nodes), ("pruned", result.pruned_branches)),
            result=f"assignments={len(result.assignments)}; seed={result.seed}",
            highlighted_vertices=tuple(a.vertex_id for a in result.assignments),
            show_map=True,
            traced=True,
        )

    def _run_mst(self) -> LabRun:
        roads = tuple(
            CandidateRoad(edge.id, edge.from_id, edge.to_id, edge.distance)
            for edge in self.circuit.graph.edges()
        )
        collector = TraceCollector()
        result = kruskal_mst(
            self.circuit.graph.vertex_ids(), roads, trace=collector
        )
        frames = _bounded_trace_frames(collector)
        return LabRun(
            frames=(*frames, f"MST total weight {result.total_weight:.1f}"),
            counters=(("examined", result.examined_edges), ("components", result.component_count)),
            result=f"connected={result.connected}; edges={len(result.edges)}",
            highlighted_edges=tuple(edge.id for edge in result.edges),
            steps=tuple(collector.snapshot()[:MAX_TRACE_STEPS]),
            show_map=True,
            traced=True,
        )

    def _run_event_heap(self) -> LabRun:
        queue = EventQueue()
        frames: list[str] = []
        steps: list[TraceStep] = []
        for event_id, event_type, trigger_time, target_id, options in (
            (1, EventType.OIL_SPILL, 5, 0, {"magnitude": 1}),
            (2, EventType.ROAD_BLOCKAGE, 5, 0, {}),
            (3, EventType.NITRO_BOOSTER, 3, 0, {"enabled": True}),
        ):
            event = queue.schedule(event_id, event_type, trigger_time, target_id, **options)
            frames.append(f"Insert {event.type.value}; heap size={len(queue)}")
            steps.append(TraceStep(
                "event_heap", "insert", vertex_id=event.event_id,
                frontier=tuple(entry.item.event_id for entry in queue._heap._entries),
                value=event.trigger_time,
            ))
        extracted_list = []
        while queue:
            event = queue.extract()
            extracted_list.append(event)
            frames.append(
                f"Extract {event.type.value}: key={event.key}; remaining={len(queue)}"
            )
            steps.append(TraceStep(
                "event_heap", "extract", vertex_id=event.event_id,
                frontier=tuple(entry.item.event_id for entry in queue._heap._entries),
                value=event.trigger_time,
            ))
        extracted = tuple(extracted_list)
        return LabRun(
            frames=(*tuple(frames), "Event heap empty"),
            counters=(("insertions", 3), ("extractions", 3)),
            result=f"order={tuple(event.event_id for event in extracted)}",
            steps=tuple(steps),
        )

    @staticmethod
    def _standings() -> tuple[ChampionshipStanding, ...]:
        return tuple(
            ChampionshipStanding(
                racer_id=racer_id,
                racer_name=f"Racer {racer_id}",
                points=points,
                wins=racer_id % 2,
                sum_finish_positions=10 + racer_id,
                best_fastest_lap=40.0 + racer_id,
                races_entered=3,
            )
            for racer_id, points in ((0, 45), (1, 68), (2, 45), (3, 61), (4, 18))
        )

    def _sort_run(self, function: object) -> LabRun:
        collector = TraceCollector()
        result = function(  # type: ignore[operator]
            self._standings(),
            compare_championship_standings,
            trace=collector,
        )
        frames = _bounded_trace_frames(collector)
        return LabRun(
            frames=(*frames, "Ranking complete"),
            counters=(("comparisons", result.comparisons),),
            steps=tuple(collector.snapshot()[:MAX_TRACE_STEPS]),
            result=f"order={tuple(standing.racer_id for standing in result.items)}",
        )

    def _run_merge(self) -> LabRun:
        return self._sort_run(merge_sort)

    def _run_quick(self) -> LabRun:
        return self._sort_run(quick_sort)

    def _run_heap_sort(self) -> LabRun:
        return self._sort_run(heap_sort)


def _final_checkpoint_id(circuit: Circuit) -> int:
    """Default Lab target: the last mandatory checkpoint (a longer, richer search)."""
    best = None
    for vertex in circuit.graph.vertices():
        if vertex.checkpoint_order is not None and (
            best is None or vertex.checkpoint_order > best.checkpoint_order
        ):
            best = vertex
    return best.id if best is not None else circuit.finish_vertex_id


def _path_edges(graph, path: tuple[int, ...]) -> tuple[int, ...]:
    edges: list[int] = []
    for a, b in zip(path, path[1:]):
        for arc in graph.neighbors(a):
            if arc.to_id == b:
                edges.append(arc.edge_id)
                break
    return tuple(edges)


def describe_step(step: TraceStep) -> str:
    """Plain-language sentence for one production trace step."""
    names = {"dijkstra": "Dijkstra", "astar": "A*", "a_star": "A*"}
    name = names.get(step.algorithm, step.algorithm.upper())
    queue = len(step.frontier)
    if step.algorithm == "bfs":
        if step.action == "discover" and step.neighbor_id is None:
            return f"BFS starts: vertex {step.vertex_id} enters the queue"
        if step.action == "discover":
            return f"BFS discovers vertex {step.neighbor_id} from {step.vertex_id} via road {step.edge_id} (queue {queue})"
        if step.action == "expand":
            return f"BFS expands vertex {step.vertex_id} (queue {queue})"
    if step.algorithm == "dfs":
        if step.action == "visit":
            return f"DFS visits vertex {step.vertex_id} (stack depth {queue})"
        if step.action == "path":
            return f"DFS explores alternative routes at vertex {step.vertex_id} (path length {queue})"
    if step.algorithm == "knapsack_dp" and step.vertex_id is not None and step.neighbor_id is not None:
        best = "" if step.value is None else f", best benefit {step.value:.0f}"
        return f"DP table cell: item {step.vertex_id}, budget {step.neighbor_id} - {step.action}{best}"
    if step.algorithm == "backtracking" and step.action == "try":
        return f"Backtracking tries placing a role at vertex {step.vertex_id}"
    cost = "" if step.value is None else f" (cost {step.value:.3f})"
    if step.action == "expand":
        return f"{name} expands vertex {step.vertex_id}{cost}"
    if step.action == "relax":
        return f"{name} relaxes road {step.edge_id}: vertex {step.vertex_id} to {step.neighbor_id}{cost}"
    return _format_trace(step)


def _format_trace(step: TraceStep) -> str:
    parts = [step.algorithm.upper(), step.action]
    if step.vertex_id is not None:
        parts.append(f"v={step.vertex_id}")
    if step.neighbor_id is not None:
        parts.append(f"to={step.neighbor_id}")
    if step.edge_id is not None:
        parts.append(f"edge={step.edge_id}")
    if step.value is not None:
        parts.append(f"value={step.value:.4f}")
    if step.frontier:
        parts.append(f"frontier={step.frontier[:8]}")
    return " | ".join(parts)


def _bounded_trace_frames(collector: TraceCollector) -> tuple[str, ...]:
    frames = tuple(
        _format_trace(step) for step in collector.snapshot()[:MAX_TRACE_STEPS]
    )
    if len(collector.steps) > MAX_TRACE_STEPS:
        frames = (*frames, f"Trace capped at {MAX_TRACE_STEPS} steps")
    return frames or ("No intermediate trace steps",)
