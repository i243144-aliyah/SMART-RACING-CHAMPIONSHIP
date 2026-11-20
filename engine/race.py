"""Deterministic fixed-step, rendering-independent race simulation."""

from __future__ import annotations

from fractions import Fraction
from math import isfinite

from algorithms.shortest_paths import dijkstra
from engine.checkpoints import advance_checkpoint_progress
from engine.events import EventBatchResult, EventEngine
from engine.opponents import plan_opponent_route, plan_refuel_route
from engine.resources import calculate_edge_traversal, collect_nitro, refuel_at_station
from engine.routing import plan_checkpoint_route
from models.circuit import Circuit
from models.costs import CostModel, CostPreset
from models.graph import TrackGraph, VertexType
from models.race import (
    RaceCommand,
    RaceCommandType,
    RaceConfig,
    RacerSnapshot,
    RacerState,
    RaceSnapshot,
    StrategyType,
)
from models.resources import DEFAULT_RESOURCE_RULES, ResourceRules


_EPSILON = 1e-12


class RaceEngine:
    """Advance one race in exact fixed ticks without rendering dependencies.

    Ticks subdivide at every command, event, arrival, stop and deadline. At a
    shared timestamp the authoritative order is commands, complete event
    batches, racer-ID ordered arrivals, route decisions, then synchronous
    motion/resource effects toward the next boundary.
    """

    def __init__(
        self,
        circuit: Circuit,
        config: RaceConfig = RaceConfig(),
        *,
        resource_rules: ResourceRules = DEFAULT_RESOURCE_RULES,
    ) -> None:
        if config.initial_nitro_charges > resource_rules.nitro_capacity:
            raise ValueError("initial nitro allocation exceeds capacity")
        self.circuit = circuit
        self.config = config
        self.rules = resource_rules
        self.graph = _clone_graph(circuit.graph)
        self.cost_model = CostModel.from_preset(
            CostPreset.BALANCED, resource_rules=resource_rules
        )
        self.checkpoint_ids = tuple(vertex.id for vertex in self.graph.checkpoints())
        self.event_engine = EventEngine(self.graph)
        for event in circuit.initial_events:
            self.event_engine.insert(event)
        self.racers = _initial_racers(circuit.start_vertex_id, config, resource_rules)
        self._commands: list[RaceCommand] = []
        self._next_command_sequence = 0
        self._tick = 0
        self._current_time = 0.0
        self._frame_accumulator = Fraction(0)
        self._fixed_fraction = Fraction(str(config.fixed_dt))
        self._event_log: list[tuple[float, tuple[int, ...]]] = []
        self._finish_order: list[int] = []
        self._fixed_main_route = (
            circuit.opponent_main_route or self._standard_route(self.racers[1])
        )
        if circuit.opponent_return_route:
            self._fixed_return_route = circuit.opponent_return_route
        else:
            fixed_return = dijkstra(
                self.graph,
                self.circuit.finish_vertex_id,
                self.circuit.start_vertex_id,
                self.cost_model,
            )
            self._fixed_return_route = (
                fixed_return.edge_ids if fixed_return.found else ()
            )
        self._fixed_detour = circuit.opponent_fixed_detour
        self._designated_shortcut_edge_id = circuit.designated_shortcut_edge_id

    @property
    def simulation_time(self) -> float:
        return self._current_time

    @property
    def complete(self) -> bool:
        return all(racer.finished or racer.dnf for racer in self.racers)

    def racer(self, racer_id: int) -> RacerState:
        for racer in self.racers:
            if racer.id == racer_id:
                return racer
        raise KeyError(f"unknown racer id {racer_id}")

    def submit_command(
        self,
        racer_id: int,
        command_type: RaceCommandType,
        *,
        trigger_time: float | None = None,
        edge_ids: tuple[int, ...] = (),
        fuel_amount: float = 0.0,
    ) -> RaceCommand:
        racer = self.racer(racer_id)
        if not racer.is_human:
            raise ValueError("human commands may target only the human racer")
        command = RaceCommand(
            racer_id=racer_id,
            type=command_type,
            trigger_time=self.simulation_time if trigger_time is None else trigger_time,
            insertion_sequence=self._next_command_sequence,
            edge_ids=edge_ids,
            fuel_amount=fuel_amount,
        )
        self._next_command_sequence += 1
        index = 0
        while index < len(self._commands) and self._commands[index].key < command.key:
            index += 1
        self._commands.insert(index, command)
        return command

    def advance(self, frame_seconds: float) -> RaceSnapshot:
        if (
            isinstance(frame_seconds, bool)
            or not isinstance(frame_seconds, (int, float))
            or not isfinite(float(frame_seconds))
            or frame_seconds < 0
        ):
            raise ValueError("frame_seconds must be finite and non-negative")
        self._frame_accumulator += Fraction(str(frame_seconds))
        while self._frame_accumulator >= self._fixed_fraction and not self.complete:
            self._step()
            self._frame_accumulator -= self._fixed_fraction
        return self.snapshot()

    def step_ticks(self, count: int = 1) -> RaceSnapshot:
        if isinstance(count, bool) or not isinstance(count, int) or count < 0:
            raise ValueError("count must be a non-negative integer")
        for _ in range(count):
            if self.complete:
                break
            self._step()
        return self.snapshot()

    def run_until_complete(self, *, max_ticks: int | None = None) -> RaceSnapshot:
        limit = max_ticks
        if limit is None:
            limit = int(self.config.time_limit / self.config.fixed_dt) + 2
        for _ in range(limit):
            if self.complete:
                break
            self._step()
        return self.snapshot()

    def snapshot(self) -> RaceSnapshot:
        return RaceSnapshot(
            simulation_time=self.simulation_time,
            tick=self._tick,
            complete=self.complete,
            racers=tuple(_snapshot_racer(racer) for racer in self.racers),
            finish_order=tuple(self._finish_order),
            event_batches=tuple(self._event_log),
        )

    def _step(self) -> None:
        tick_start = self.simulation_time
        tick_end = min(
            tick_start + self.config.fixed_dt,
            self.config.time_limit,
        )
        now = tick_start
        pending_arrivals: tuple[RacerState, ...] = ()
        while True:
            self._current_time = now
            # Commands and complete event batches precede arrivals/finishes at
            # the same timestamp. Arriving racers select no new edge until the
            # next preparation phase, after these updates are visible.
            self._apply_due_commands(now)
            self._apply_due_events(now)
            for racer in pending_arrivals:
                if not racer.finished and not racer.dnf:
                    self._arrive(racer, now)
            pending_arrivals = ()

            if self.complete:
                break
            if now + _EPSILON >= self.config.time_limit:
                for racer in self.racers:
                    if not racer.finished and not racer.dnf:
                        self._mark_dnf(racer, "race time limit expired", now)
                break
            if now + _EPSILON >= tick_end:
                break

            self._prepare_racers(now)
            if self.complete:
                break
            boundary = self._next_boundary(now, tick_end)
            pending_arrivals = self._advance_all(boundary - now, boundary)
            now = boundary

        self._current_time = now
        self._tick += 1

    def _next_boundary(self, now: float, tick_end: float) -> float:
        boundary = tick_end
        if self._commands:
            trigger = float(self._commands[0].trigger_time)
            if now + _EPSILON < trigger < boundary:
                boundary = trigger
        try:
            trigger = float(self.event_engine.queue.peek().trigger_time)
        except IndexError:
            trigger = boundary
        if now + _EPSILON < trigger < boundary:
            boundary = trigger
        for racer in self.racers:
            if racer.finished or racer.dnf:
                continue
            if racer.stop_time_remaining > _EPSILON:
                candidate = now + racer.stop_time_remaining
                if candidate < boundary:
                    boundary = candidate
            elif racer.current_edge_id is not None:
                candidate = now + max(
                    0.0, racer.edge_travel_time - racer.edge_elapsed
                )
                if candidate < boundary:
                    boundary = candidate
        return max(now, boundary)

    def _apply_due_commands(self, now: float) -> None:
        while self._commands and self._commands[0].trigger_time <= now + _EPSILON:
            command = self._commands.pop(0)
            self._apply_command(command)

    def _apply_command(self, command: RaceCommand) -> None:
        racer = self.racer(command.racer_id)
        racer.last_command_error = None
        if racer.finished or racer.dnf:
            racer.last_command_error = "racer is no longer active"
            return
        if command.type is RaceCommandType.SET_ROUTE:
            if racer.current_edge_id is not None:
                racer.last_command_error = "route may be selected only at a vertex"
                return
            try:
                _validate_edge_route(self.graph, racer.current_vertex_id, command.edge_ids)
            except ValueError as exc:
                racer.last_command_error = str(exc)
                return
            racer.selected_route = command.edge_ids
            racer.waiting_for_route = False
        elif command.type is RaceCommandType.REPLAN:
            racer.selected_route = ()
            racer.waiting_for_route = False
        elif command.type is RaceCommandType.ACTIVATE_NITRO:
            if racer.current_edge_id is not None:
                racer.last_command_error = "nitro may be activated only at an edge boundary"
            elif racer.nitro_seconds_remaining > _EPSILON:
                racer.last_command_error = "nitro is already active"
            elif racer.nitro_charges < 1:
                racer.last_command_error = "no nitro charge available"
            else:
                racer.nitro_charges -= 1
                racer.nitro_seconds_remaining = self.rules.nitro_duration
        elif command.type is RaceCommandType.REFUEL:
            if racer.current_edge_id is not None:
                racer.last_command_error = "refuel is allowed only at a vertex"
                return
            try:
                result = refuel_at_station(
                    self.graph.vertex(racer.current_vertex_id),
                    racer.fuel,
                    command.fuel_amount,
                    rules=self.rules,
                )
            except ValueError as exc:
                racer.last_command_error = str(exc)
                return
            racer.fuel = result.ending_fuel
            racer.stop_time_remaining += result.stop_time
            racer.waiting_for_route = False

    def _apply_due_events(self, now: float) -> None:
        while True:
            batch = self.event_engine.process_next_batch(up_to_time=now)
            if batch is None:
                return
            self._record_event_batch(batch)
            for racer in self.racers:
                if racer.finished or racer.dnf:
                    continue
                # Mid-edge racers complete their current edge. Their remaining
                # route is still invalidated and is replanned on arrival.
                racer.selected_route = ()
                racer.waiting_for_route = False

    def _record_event_batch(self, batch: EventBatchResult) -> None:
        self._event_log.append(
            (batch.trigger_time, tuple(event.event_id for event in batch.events))
        )

    def _prepare_racers(self, now: float) -> None:
        for racer in self.racers:
            if (
                racer.finished
                or racer.dnf
                or racer.current_edge_id is not None
                or racer.stop_time_remaining > _EPSILON
            ):
                continue
            self._service_opponent(racer)
            if racer.stop_time_remaining > _EPSILON:
                continue
            for _ in range(3):
                if not racer.selected_route:
                    racer.selected_route = self._choose_route(racer)
                if not racer.selected_route:
                    if racer.is_human and not self.config.auto_route_human:
                        racer.waiting_for_route = True
                    elif self.event_engine.has_pending_route_recovery():
                        racer.waiting_for_route = True
                    else:
                        self._mark_dnf(
                            racer,
                            "no legal route and no pending recovery event",
                            now,
                        )
                    break
                if self._enter_next_edge(racer, now):
                    break
                if racer.dnf or racer.waiting_for_route:
                    break

    def _advance_all(
        self,
        duration: float,
        boundary: float,
    ) -> tuple[RacerState, ...]:
        arrivals: list[RacerState] = []
        for racer in self.racers:
            if racer.finished or racer.dnf:
                continue
            if racer.stop_time_remaining > _EPSILON:
                consumed = min(duration, racer.stop_time_remaining)
                racer.stop_time_remaining = max(
                    0.0, racer.stop_time_remaining - consumed
                )
                racer.nitro_seconds_remaining = max(
                    0.0, racer.nitro_seconds_remaining - consumed
                )
            elif racer.current_edge_id is not None:
                racer.edge_elapsed = min(
                    racer.edge_travel_time,
                    racer.edge_elapsed + duration,
                )
                racer.edge_progress = (
                    1.0
                    if racer.edge_travel_time <= _EPSILON
                    else min(1.0, racer.edge_elapsed / racer.edge_travel_time)
                )
                racer.nitro_seconds_remaining = max(
                    racer.edge_nitro_end,
                    racer.edge_nitro_start
                    - min(racer.edge_elapsed, racer.edge_nitro_used),
                )
                if racer.edge_elapsed + _EPSILON >= racer.edge_travel_time:
                    arrivals.append(racer)
            else:
                racer.nitro_seconds_remaining = max(
                    0.0, racer.nitro_seconds_remaining - duration
                )
            racer.elapsed_time = boundary
        return tuple(arrivals)

    def _choose_route(self, racer: RacerState) -> tuple[int, ...]:
        racer.waiting_for_route = False
        if racer.is_human:
            return self._standard_route(racer) if self.config.auto_route_human else ()
        station_route = plan_refuel_route(
            self.graph,
            racer,
            self.cost_model,
            resource_rules=self.rules,
        )
        if station_route:
            return station_route
        if racer.strategy is StrategyType.FIXED_MAIN:
            if not racer.returning_to_start:
                main = _legal_route_suffix(
                    self.graph, racer.current_vertex_id, self._fixed_main_route
                )
                if main:
                    return main
            else:
                return_route = _legal_route_suffix(
                    self.graph, racer.current_vertex_id, self._fixed_return_route
                )
                if return_route:
                    return return_route
                detour = _legal_route_suffix(
                    self.graph, racer.current_vertex_id, self._fixed_detour
                )
                if detour:
                    return detour
            return ()
        return plan_opponent_route(
            self.graph,
            racer,
            self.checkpoint_ids,
            self.circuit.finish_vertex_id,
            self.circuit.start_vertex_id,
            self.cost_model,
            designated_shortcut_edge_id=self._designated_shortcut_edge_id,
            resource_rules=self.rules,
        )

    def _standard_route(self, racer: RacerState) -> tuple[int, ...]:
        if racer.returning_to_start:
            return self._return_route(racer)
        plan = plan_checkpoint_route(
            self.graph,
            racer.current_vertex_id,
            self.checkpoint_ids[racer.next_checkpoint_index :],
            self.circuit.finish_vertex_id,
            self.cost_model,
        )
        return plan.edge_ids if plan.found else ()

    def _return_route(self, racer: RacerState) -> tuple[int, ...]:
        plan = dijkstra(
            self.graph,
            racer.current_vertex_id,
            self.circuit.start_vertex_id,
            self.cost_model,
        )
        return plan.edge_ids if plan.found else ()

    def _enter_next_edge(self, racer: RacerState, now: float) -> bool:
        edge_id = racer.selected_route[0]
        arc = None
        for candidate in self.graph.neighbors(racer.current_vertex_id):
            if candidate.edge_id == edge_id:
                arc = candidate
                break
        if arc is None:
            racer.selected_route = ()
            racer.waiting_for_route = False
            return False
        edge = self.graph.edge(edge_id)
        metrics = self.cost_model.effective_metrics(edge)
        traversal = calculate_edge_traversal(
            edge,
            nitro_seconds_remaining=racer.nitro_seconds_remaining,
            normal_time=metrics.time,
            rules=self.rules,
        )
        if racer.fuel + _EPSILON < traversal.fuel_used:
            vertex = self.graph.vertex(racer.current_vertex_id)
            if vertex.type is VertexType.FUEL_STATION and vertex.active:
                if racer.is_human:
                    racer.waiting_for_route = True
                    racer.last_command_error = "refuel required before next edge"
                    return False
                purchase = min(
                    self.rules.max_fuel_purchase,
                    self.rules.fuel_capacity - racer.fuel,
                )
                if purchase > _EPSILON:
                    result = refuel_at_station(
                        vertex, racer.fuel, purchase, rules=self.rules
                    )
                    racer.fuel = result.ending_fuel
                    racer.stop_time_remaining += result.stop_time
                    return False
            recovery_route = plan_refuel_route(
                self.graph,
                racer,
                self.cost_model,
                resource_rules=self.rules,
                require_below_quarter=False,
            )
            if recovery_route:
                racer.selected_route = recovery_route
                racer.waiting_for_route = False
                return False
            self._mark_dnf(racer, "insufficient fuel for next edge", now)
            return False
        racer.fuel = max(0.0, racer.fuel - traversal.fuel_used)
        racer.selected_route = racer.selected_route[1:]
        racer.current_edge_id = edge.id
        racer.edge_from_id = arc.from_id
        racer.edge_to_id = arc.to_id
        racer.edge_progress = 0.0
        racer.edge_elapsed = 0.0
        racer.edge_travel_time = traversal.actual_time
        racer.edge_nitro_start = racer.nitro_seconds_remaining
        racer.edge_nitro_used = traversal.nitro_seconds_used
        racer.edge_nitro_end = traversal.nitro_seconds_remaining
        if edge.is_shortcut:
            racer.used_shortcut_lap = racer.lap
        return True

    def _arrive(self, racer: RacerState, arrival_time: float) -> None:
        assert racer.edge_to_id is not None
        racer.current_vertex_id = racer.edge_to_id
        racer.current_edge_id = None
        racer.edge_from_id = None
        racer.edge_to_id = None
        racer.edge_progress = 0.0
        racer.edge_elapsed = 0.0
        racer.edge_travel_time = 0.0
        racer.nitro_seconds_remaining = racer.edge_nitro_end
        racer.edge_nitro_start = 0.0
        racer.edge_nitro_used = 0.0
        racer.edge_nitro_end = 0.0
        racer.elapsed_time = arrival_time
        vertex = self.graph.vertex(racer.current_vertex_id)

        if vertex.type is VertexType.NITRO_PICKUP and vertex.active:
            racer.nitro_charges = collect_nitro(
                vertex, racer.nitro_charges, rules=self.rules
            )
            self.event_engine.consume_nitro_pickup(vertex.id)

        progress = advance_checkpoint_progress(
            (racer.current_vertex_id,),
            self.checkpoint_ids,
            next_index=racer.next_checkpoint_index,
        )
        racer.next_checkpoint_index = progress.next_index

        if racer.returning_to_start:
            if racer.current_vertex_id == self.circuit.start_vertex_id:
                racer.returning_to_start = False
                racer.next_checkpoint_index = 0
                racer.selected_route = ()
                racer.lap_start_time = arrival_time
            return

        if (
            racer.current_vertex_id == self.circuit.finish_vertex_id
            and racer.next_checkpoint_index == len(self.checkpoint_ids)
        ):
            lap_time = arrival_time - racer.lap_start_time
            if racer.fastest_lap is None or lap_time < racer.fastest_lap:
                racer.fastest_lap = lap_time
            racer.lap += 1
            racer.selected_route = ()
            if racer.lap >= self.config.laps:
                racer.finished = True
                racer.finish_time = arrival_time
                racer.elapsed_time = arrival_time
                self._finish_order.append(racer.id)
            else:
                racer.returning_to_start = True

    def _service_opponent(self, racer: RacerState) -> None:
        if racer.is_human or racer.fuel >= 25.0:
            return
        vertex = self.graph.vertex(racer.current_vertex_id)
        if vertex.type is not VertexType.FUEL_STATION or not vertex.active:
            return
        purchase = min(self.rules.max_fuel_purchase, self.rules.fuel_capacity - racer.fuel)
        if purchase <= _EPSILON:
            return
        result = refuel_at_station(vertex, racer.fuel, purchase, rules=self.rules)
        racer.fuel = result.ending_fuel
        racer.stop_time_remaining += result.stop_time
        racer.selected_route = ()

    def _mark_dnf(self, racer: RacerState, reason: str, when: float) -> None:
        racer.dnf = True
        racer.dnf_reason = reason
        racer.elapsed_time = when
        racer.waiting_for_route = False
        racer.selected_route = ()


def run_headless_demo(
    circuit: Circuit,
    *,
    config: RaceConfig = RaceConfig(),
) -> RaceSnapshot:
    """Run the standard four-racer demonstration to a terminal snapshot."""
    engine = RaceEngine(circuit, config)
    return engine.run_until_complete()


def _initial_racers(
    start_vertex_id: int,
    config: RaceConfig,
    rules: ResourceRules,
) -> list[RacerState]:
    definitions = (
        (0, "Player", True, StrategyType.HUMAN),
        (1, "Fixed Route", False, StrategyType.FIXED_MAIN),
        (2, "Shortcut First", False, StrategyType.SHORTCUT_FIRST),
        (3, "Minimum Distance", False, StrategyType.MINIMUM_DISTANCE),
    )
    return [
        RacerState(
            id=racer_id,
            name=name,
            is_human=is_human,
            strategy=strategy,
            current_vertex_id=start_vertex_id,
            fuel=rules.fuel_capacity,
            nitro_charges=config.initial_nitro_charges,
        )
        for racer_id, name, is_human, strategy in definitions
    ]


def _clone_graph(source: TrackGraph) -> TrackGraph:
    graph = TrackGraph()
    for vertex in source.vertices():
        graph.add_vertex(vertex)
    for edge in source.edges():
        graph.add_edge(edge)
    return graph


def _snapshot_racer(racer: RacerState) -> RacerSnapshot:
    return RacerSnapshot(
        id=racer.id,
        name=racer.name,
        strategy=racer.strategy,
        current_vertex_id=racer.current_vertex_id,
        current_edge_id=racer.current_edge_id,
        edge_progress=racer.edge_progress,
        selected_route=racer.selected_route,
        fuel=racer.fuel,
        nitro_charges=racer.nitro_charges,
        nitro_seconds_remaining=racer.nitro_seconds_remaining,
        lap=racer.lap,
        next_checkpoint_index=racer.next_checkpoint_index,
        returning_to_start=racer.returning_to_start,
        elapsed_time=racer.elapsed_time,
        fastest_lap=racer.fastest_lap,
        finish_time=racer.finish_time,
        finished=racer.finished,
        dnf=racer.dnf,
        dnf_reason=racer.dnf_reason,
        waiting_for_route=racer.waiting_for_route,
        stop_time_remaining=racer.stop_time_remaining,
    )


def _validate_edge_route(
    graph: TrackGraph,
    start_vertex_id: int,
    edge_ids: tuple[int, ...],
) -> int:
    current = start_vertex_id
    for edge_id in edge_ids:
        arc = None
        for candidate in graph.neighbors(current):
            if candidate.edge_id == edge_id:
                arc = candidate
                break
        if arc is None:
            raise ValueError(
                f"edge {edge_id} is blocked, missing, or illegal from vertex {current}"
            )
        current = arc.to_id
    return current


def _route_is_legal(
    graph: TrackGraph,
    start_vertex_id: int,
    edge_ids: tuple[int, ...],
) -> bool:
    try:
        _validate_edge_route(graph, start_vertex_id, edge_ids)
    except ValueError:
        return False
    return bool(edge_ids)


def _legal_route_suffix(
    graph: TrackGraph,
    current_vertex_id: int,
    edge_ids: tuple[int, ...],
) -> tuple[int, ...]:
    for index in range(len(edge_ids)):
        candidate = edge_ids[index:]
        if _route_is_legal(graph, current_vertex_id, candidate):
            return candidate
    return ()

