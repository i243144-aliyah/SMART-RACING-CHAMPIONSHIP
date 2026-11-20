"""Deterministic event heap, lazy cancellation, expiry, and overlapping effects."""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Final

from algorithms.heap import BinaryMinHeap
from models.events import (
    DEFAULT_EVENT_DURATIONS,
    EDGE_EVENT_TYPES,
    Event,
    EventType,
)
from models.graph import EdgeStatus, TrackGraph, VertexType


_DEFAULT_DURATION: Final = object()


class EventQueue:
    """Custom-heap event queue ordered by the exact required triple."""

    def __init__(self) -> None:
        self._heap: BinaryMinHeap[Event] = BinaryMinHeap()
        self._events: dict[int, Event] = {}
        self._known_ids: set[int] = set()
        self._known_sequences: set[int] = set()
        self._cancelled_ids: set[int] = set()
        self._next_sequence = 0

    def __len__(self) -> int:
        return sum(
            1
            for event_id in self._events
            if event_id not in self._cancelled_ids
        )

    @property
    def storage_size(self) -> int:
        """Heap entries including lazily retained cancelled events."""
        return len(self._heap)

    @property
    def next_sequence(self) -> int:
        return self._next_sequence

    def has_known_id(self, event_id: int) -> bool:
        return event_id in self._known_ids

    def insert(self, event: Event) -> None:
        if event.event_id in self._known_ids:
            raise ValueError(f"duplicate event id {event.event_id}")
        if event.insertion_sequence in self._known_sequences:
            raise ValueError(
                f"duplicate insertion sequence {event.insertion_sequence}"
            )
        self._known_ids.add(event.event_id)
        self._known_sequences.add(event.insertion_sequence)
        self._events[event.event_id] = event
        if event.cancelled:
            self._cancelled_ids.add(event.event_id)
        self._next_sequence = max(self._next_sequence, event.insertion_sequence + 1)
        self._heap.push(event.key, event)

    def schedule(
        self,
        event_id: int,
        event_type: EventType,
        trigger_time: float,
        target_id: int,
        *,
        duration: float | None | object = _DEFAULT_DURATION,
        enabled: bool | None = None,
        magnitude: float | None = None,
        is_expiration: bool = False,
        source_event_id: int | None = None,
    ) -> Event:
        actual_duration = (
            DEFAULT_EVENT_DURATIONS[event_type]
            if duration is _DEFAULT_DURATION
            else duration
        )
        event = Event(
            event_id=event_id,
            type=event_type,
            trigger_time=trigger_time,
            insertion_sequence=self._next_sequence,
            target_id=target_id,
            duration=actual_duration,
            enabled=enabled,
            magnitude=magnitude,
            is_expiration=is_expiration,
            source_event_id=source_event_id,
        )
        self.insert(event)
        return event

    def cancel(self, event_id: int) -> None:
        if event_id not in self._events:
            raise KeyError(f"unknown queued event id {event_id}")
        if event_id in self._cancelled_ids:
            return
        self._cancelled_ids.add(event_id)
        self._events[event_id] = replace(self._events[event_id], cancelled=True)

    def event(self, event_id: int) -> Event:
        try:
            return self._events[event_id]
        except KeyError as exc:
            raise KeyError(f"unknown queued event id {event_id}") from exc

    def pending_events(self) -> tuple[Event, ...]:
        """Return live queued records for deterministic recovery inspection."""
        return tuple(
            event
            for event_id, event in self._events.items()
            if event_id not in self._cancelled_ids
        )

    def _discard_cancelled_top(self) -> None:
        while self._heap:
            _key, event = self._heap.peek()
            if event.event_id not in self._cancelled_ids:
                return
            self._heap.pop()
            self._events.pop(event.event_id, None)
            self._cancelled_ids.discard(event.event_id)

    def peek(self) -> Event:
        self._discard_cancelled_top()
        if not self._heap:
            raise IndexError("peek from empty event queue")
        return self._heap.peek()[1]

    def extract(self) -> Event:
        self._discard_cancelled_top()
        if not self._heap:
            raise IndexError("extract from empty event queue")
        _key, event = self._heap.pop()
        self._events.pop(event.event_id, None)
        return event


@dataclass(frozen=True, slots=True)
class EventBatchResult:
    trigger_time: float
    events: tuple[Event, ...]
    affected_edge_ids: tuple[int, ...]
    affected_vertex_ids: tuple[int, ...]
    route_recalculation_required: bool


class EventEngine:
    """Apply complete same-time batches and recompute aggregate graph effects."""

    def __init__(self, graph: TrackGraph) -> None:
        self.graph = graph
        self.queue = EventQueue()
        self._active_effects: dict[int, Event] = {}
        self._base_edge_status = {edge.id: edge.status for edge in graph.edges()}
        self._base_service_active = {
            vertex.id: vertex.active
            for vertex in graph.vertices()
            if vertex.type in {VertexType.FUEL_STATION, VertexType.NITRO_PICKUP}
        }
        self._next_internal_event_id = 1_000_000_000

    def schedule(
        self,
        event_id: int,
        event_type: EventType,
        trigger_time: float,
        target_id: int,
        *,
        duration: float | None | object = _DEFAULT_DURATION,
        enabled: bool | None = None,
        magnitude: float | None = None,
    ) -> Event:
        actual_duration = (
            DEFAULT_EVENT_DURATIONS[event_type]
            if duration is _DEFAULT_DURATION
            else duration
        )
        event = Event(
            event_id=event_id,
            type=event_type,
            trigger_time=trigger_time,
            insertion_sequence=self.queue.next_sequence,
            target_id=target_id,
            duration=actual_duration,
            enabled=enabled,
            magnitude=magnitude,
        )
        self._validate_event(event)
        self.queue.insert(event)
        return event

    def insert(self, event: Event) -> None:
        """Validate and insert a predefined event preserving its sequence."""
        self._validate_event(event)
        self.queue.insert(event)

    def cancel(self, event_id: int) -> None:
        self.queue.cancel(event_id)

    def has_pending_route_recovery(self) -> bool:
        """Whether a queued edge-state event may restore route connectivity."""
        for event in self.queue.pending_events():
            if event.type is EventType.ROAD_BLOCKAGE and (
                event.is_expiration or event.enabled is False
            ):
                return True
            if event.type is EventType.SHORTCUT_TOGGLE and (
                event.is_expiration or event.enabled is True
            ):
                return True
        return False

    def consume_nitro_pickup(self, vertex_id: int) -> None:
        """Make collection authoritative so an old expiry cannot resurrect it."""
        vertex = self.graph.vertex(vertex_id)
        if vertex.type is not VertexType.NITRO_PICKUP:
            raise ValueError("only a nitro pickup may be consumed")
        self._remove_matching(EventType.NITRO_BOOSTER, vertex_id)
        self._base_service_active[vertex_id] = False
        self.graph.set_service_active(vertex_id, False)

    def process_next_batch(self, *, up_to_time: float) -> EventBatchResult | None:
        try:
            first = self.queue.peek()
        except IndexError:
            return None
        if first.trigger_time > up_to_time:
            return None
        trigger_time = float(first.trigger_time)
        events: list[Event] = []
        affected_edges: set[int] = set()
        affected_vertices: set[int] = set()
        while True:
            try:
                event = self.queue.peek()
            except IndexError:
                break
            if float(event.trigger_time) != trigger_time:
                break
            event = self.queue.extract()
            events.append(event)
            if event.type in EDGE_EVENT_TYPES:
                affected_edges.add(event.target_id)
            else:
                affected_vertices.add(event.target_id)
            if event.is_expiration:
                self._active_effects.pop(event.source_event_id, None)
                continue
            self._apply_event(event)
            if event.duration is not None and event.event_id in self._active_effects:
                self._schedule_expiration(event)

        for edge_id in affected_edges:
            self._recompute_edge(edge_id)
        for vertex_id in affected_vertices:
            self._recompute_service(vertex_id)
        return EventBatchResult(
            trigger_time=trigger_time,
            events=tuple(events),
            affected_edge_ids=self._ordered_ids(affected_edges),
            affected_vertex_ids=self._ordered_ids(affected_vertices),
            route_recalculation_required=bool(affected_edges or affected_vertices),
        )

    @staticmethod
    def _ordered_ids(values: set[int]) -> tuple[int, ...]:
        ordered: list[int] = []
        for value in values:
            index = 0
            while index < len(ordered) and ordered[index] < value:
                index += 1
            ordered.insert(index, value)
        return tuple(ordered)

    def _validate_event(self, event: Event) -> None:
        if event.type in EDGE_EVENT_TYPES:
            try:
                edge = self.graph.edge(event.target_id)
            except KeyError as exc:
                raise ValueError(f"event target edge {event.target_id} does not exist") from exc
            if event.type is EventType.SHORTCUT_TOGGLE:
                if not edge.is_shortcut:
                    raise ValueError("shortcut event target is not a shortcut edge")
                if event.enabled is None:
                    raise ValueError("shortcut events require enabled=True/False")
            if event.type is EventType.SPEED_RESTRICTION and event.magnitude is None:
                raise ValueError("speed restriction requires a speed-cap magnitude")
        else:
            try:
                vertex = self.graph.vertex(event.target_id)
            except KeyError as exc:
                raise ValueError(f"event target vertex {event.target_id} does not exist") from exc
            expected = (
                VertexType.FUEL_STATION
                if event.type is EventType.FUEL_STATION_AVAILABILITY
                else VertexType.NITRO_PICKUP
            )
            if vertex.type is not expected:
                raise ValueError(f"event target is not a {expected.value}")
            if event.enabled is None:
                raise ValueError("service events require enabled=True/False")

    def _apply_event(self, event: Event) -> None:
        if event.type is EventType.ROAD_BLOCKAGE and event.enabled is False:
            self._remove_matching(EventType.ROAD_BLOCKAGE, event.target_id)
            return
        self._active_effects[event.event_id] = event

    def _remove_matching(self, event_type: EventType, target_id: int) -> None:
        for event_id in tuple(self._active_effects):
            event = self._active_effects[event_id]
            if event.type is event_type and event.target_id == target_id:
                del self._active_effects[event_id]

    def _schedule_expiration(self, source: Event) -> None:
        while self.queue.has_known_id(self._next_internal_event_id):
            self._next_internal_event_id += 1
        self.queue.schedule(
            self._next_internal_event_id,
            source.type,
            float(source.trigger_time) + float(source.duration),
            source.target_id,
            duration=None,
            enabled=source.enabled,
            magnitude=source.magnitude,
            is_expiration=True,
            source_event_id=source.event_id,
        )
        self._next_internal_event_id += 1

    def _effects_for(self, event_type: EventType, target_id: int) -> tuple[Event, ...]:
        return tuple(
            event
            for event in self._active_effects.values()
            if event.type is event_type and event.target_id == target_id
        )

    @staticmethod
    def _latest(events: tuple[Event, ...]) -> Event | None:
        latest: Event | None = None
        for event in events:
            if latest is None or (
                event.trigger_time,
                event.insertion_sequence,
            ) > (latest.trigger_time, latest.insertion_sequence):
                latest = event
        return latest

    def _recompute_edge(self, edge_id: int) -> None:
        status = self._base_edge_status[edge_id]
        shortcut = self._latest(self._effects_for(EventType.SHORTCUT_TOGGLE, edge_id))
        if shortcut is not None:
            status = EdgeStatus.OPEN if shortcut.enabled else EdgeStatus.BLOCKED
        blockages = self._effects_for(EventType.ROAD_BLOCKAGE, edge_id)
        if any(event.enabled is not False for event in blockages):
            status = EdgeStatus.BLOCKED
        oil_effects = self._effects_for(EventType.OIL_SPILL, edge_id)
        difficulty_modifier = 0
        for event in oil_effects:
            difficulty_modifier = max(difficulty_modifier, int(event.magnitude or 1))
        speed_effects = self._effects_for(EventType.SPEED_RESTRICTION, edge_id)
        speed_cap: float | None = None
        for event in speed_effects:
            cap = float(event.magnitude or 0)
            if cap > 0 and (speed_cap is None or cap < speed_cap):
                speed_cap = cap
        self.graph.set_edge_status(edge_id, status)
        self.graph.set_edge_effects(
            edge_id,
            difficulty_modifier=difficulty_modifier,
            speed_cap=speed_cap,
        )

    def _recompute_service(self, vertex_id: int) -> None:
        vertex_type = self.graph.vertex(vertex_id).type
        event_type = (
            EventType.FUEL_STATION_AVAILABILITY
            if vertex_type is VertexType.FUEL_STATION
            else EventType.NITRO_BOOSTER
        )
        latest = self._latest(self._effects_for(event_type, vertex_id))
        active = self._base_service_active[vertex_id] if latest is None else bool(latest.enabled)
        self.graph.set_service_active(vertex_id, active)

