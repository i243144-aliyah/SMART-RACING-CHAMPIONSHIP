"""Event heap ordering, cancellation, expiry, targets, and overlap semantics."""

from __future__ import annotations

import pytest

from engine.events import EventEngine, EventQueue
from models.costs import CostModel
from models.events import EVENT_PRIORITIES, Event, EventType
from models.graph import Edge, EdgeStatus, TrackGraph, Vertex, VertexType


def _event_graph() -> TrackGraph:
    graph = TrackGraph()
    graph.add_vertex(Vertex(0, 0, 0, VertexType.START))
    graph.add_vertex(Vertex(1, 10, 0, VertexType.FINISH))
    graph.add_vertex(Vertex(2, 2, 2, VertexType.FUEL_STATION))
    graph.add_vertex(Vertex(3, 3, 2, VertexType.NITRO_PICKUP, active=False))
    graph.add_edge(
        Edge(0, 0, 1, 10, 10, 5, 2, is_shortcut=True, directed=True)
    )
    return graph


def test_exact_priorities_and_event_queue_triple_order() -> None:
    assert EVENT_PRIORITIES == {
        EventType.ROAD_BLOCKAGE: 1,
        EventType.SHORTCUT_TOGGLE: 2,
        EventType.OIL_SPILL: 3,
        EventType.SPEED_RESTRICTION: 4,
        EventType.FUEL_STATION_AVAILABILITY: 5,
        EventType.NITRO_BOOSTER: 6,
    }
    queue = EventQueue()
    queue.insert(Event(1, EventType.OIL_SPILL, 5, 2, 0, magnitude=1))
    queue.insert(Event(2, EventType.ROAD_BLOCKAGE, 5, 1, 0))
    queue.insert(Event(3, EventType.OIL_SPILL, 5, 0, 0, magnitude=1))
    queue.insert(Event(4, EventType.NITRO_BOOSTER, 4, 3, 3, enabled=True))

    assert [queue.extract().event_id for _ in range(4)] == [4, 2, 3, 1]


def test_lazy_cancellation_retains_storage_until_heap_top() -> None:
    queue = EventQueue()
    queue.schedule(1, EventType.ROAD_BLOCKAGE, 1, 0)
    queue.schedule(2, EventType.ROAD_BLOCKAGE, 2, 0)
    queue.cancel(1)

    assert queue.event(1).cancelled is True
    assert len(queue) == 1
    assert queue.storage_size == 2
    assert queue.peek().event_id == 2
    assert queue.storage_size == 1


def test_insertion_sequence_uniqueness_is_historical() -> None:
    queue = EventQueue()
    queue.insert(Event(1, EventType.ROAD_BLOCKAGE, 1, 7, 0))
    assert queue.extract().event_id == 1

    with pytest.raises(ValueError, match="duplicate insertion sequence 7"):
        queue.insert(Event(2, EventType.ROAD_BLOCKAGE, 2, 7, 0))


def test_same_time_six_event_types_apply_in_heap_order_before_recalculation() -> None:
    graph = _event_graph()
    engine = EventEngine(graph)
    engine.schedule(10, EventType.NITRO_BOOSTER, 10, 3, enabled=True)
    engine.schedule(11, EventType.FUEL_STATION_AVAILABILITY, 10, 2, enabled=False)
    engine.schedule(12, EventType.SPEED_RESTRICTION, 10, 0, magnitude=1.0)
    engine.schedule(13, EventType.OIL_SPILL, 10, 0, magnitude=2)
    engine.schedule(14, EventType.SHORTCUT_TOGGLE, 10, 0, enabled=True)
    engine.schedule(15, EventType.ROAD_BLOCKAGE, 10, 0)

    batch = engine.process_next_batch(up_to_time=10)

    assert batch is not None
    assert [event.type for event in batch.events] == list(EventType)
    assert batch.route_recalculation_required is True
    assert graph.edge(0).status is EdgeStatus.BLOCKED
    assert graph.edge(0).difficulty_modifier == 2
    assert graph.edge(0).speed_cap == 1.0
    assert graph.vertex(2).active is False
    assert graph.vertex(3).active is True


def test_explicit_expiration_restores_base_state() -> None:
    graph = _event_graph()
    engine = EventEngine(graph)
    engine.schedule(1, EventType.ROAD_BLOCKAGE, 0, 0, duration=5)

    applied = engine.process_next_batch(up_to_time=0)
    assert applied is not None
    assert graph.edge(0).status is EdgeStatus.BLOCKED
    expiry = engine.queue.peek()
    assert expiry.is_expiration is True
    assert expiry.source_event_id == 1
    assert expiry.trigger_time == 5

    cleared = engine.process_next_batch(up_to_time=5)
    assert cleared is not None
    assert graph.edge(0).status is EdgeStatus.OPEN


def test_overlapping_effects_expire_independently() -> None:
    graph = _event_graph()
    engine = EventEngine(graph)
    engine.schedule(1, EventType.OIL_SPILL, 0, 0, duration=10, magnitude=2)
    engine.schedule(2, EventType.OIL_SPILL, 1, 0, duration=20, magnitude=3)

    engine.process_next_batch(up_to_time=0)
    assert graph.edge(0).difficulty_modifier == 2
    engine.process_next_batch(up_to_time=1)
    assert graph.edge(0).difficulty_modifier == 3
    engine.process_next_batch(up_to_time=10)
    assert graph.edge(0).difficulty_modifier == 3
    assert CostModel().effective_metrics(graph.edge(0)).time > graph.edge(0).base_time
    engine.process_next_batch(up_to_time=21)
    assert graph.edge(0).difficulty_modifier == 0


def test_strictest_speed_cap_survives_other_expiration() -> None:
    graph = _event_graph()
    engine = EventEngine(graph)
    engine.schedule(1, EventType.SPEED_RESTRICTION, 0, 0, duration=5, magnitude=3)
    engine.schedule(2, EventType.SPEED_RESTRICTION, 0, 0, duration=10, magnitude=2)

    engine.process_next_batch(up_to_time=0)
    assert graph.edge(0).speed_cap == 2
    engine.process_next_batch(up_to_time=5)
    assert graph.edge(0).speed_cap == 2
    engine.process_next_batch(up_to_time=10)
    assert graph.edge(0).speed_cap is None


def test_invalid_event_targets_and_states_are_rejected() -> None:
    engine = EventEngine(_event_graph())
    with pytest.raises(ValueError, match="does not exist"):
        engine.schedule(1, EventType.ROAD_BLOCKAGE, 0, 99)
    with pytest.raises(ValueError, match="not a FuelStation"):
        engine.schedule(
            2, EventType.FUEL_STATION_AVAILABILITY, 0, 3, enabled=False
        )
    with pytest.raises(ValueError, match="require enabled"):
        engine.schedule(3, EventType.SHORTCUT_TOGGLE, 0, 0)
    with pytest.raises(ValueError, match="speed-cap"):
        engine.schedule(4, EventType.SPEED_RESTRICTION, 0, 0)


def test_failed_event_schedule_is_atomic_and_id_can_be_reused() -> None:
    engine = EventEngine(_event_graph())

    with pytest.raises(ValueError, match="does not exist"):
        engine.schedule(7, EventType.ROAD_BLOCKAGE, 0, 99)

    assert engine.queue.storage_size == 0
    assert engine.queue.has_known_id(7) is False
    event = engine.schedule(7, EventType.ROAD_BLOCKAGE, 1, 0)
    assert event.event_id == 7


def test_idempotent_current_state_events_are_valid_deterministic_noops() -> None:
    graph = _event_graph()
    engine = EventEngine(graph)
    engine.schedule(1, EventType.ROAD_BLOCKAGE, 0, 0, enabled=False)
    engine.schedule(2, EventType.SHORTCUT_TOGGLE, 0, 0, enabled=True)
    engine.schedule(
        3, EventType.FUEL_STATION_AVAILABILITY, 0, 2, enabled=True
    )
    engine.schedule(4, EventType.NITRO_BOOSTER, 0, 3, enabled=False)

    batch = engine.process_next_batch(up_to_time=0)

    assert batch is not None
    assert [event.event_id for event in batch.events] == [1, 2, 3, 4]
    assert graph.edge(0).status is EdgeStatus.OPEN
    assert graph.vertex(2).active is True
    assert graph.vertex(3).active is False


def test_consumed_nitro_pickup_stays_inactive_after_event_expiry() -> None:
    graph = _event_graph()
    engine = EventEngine(graph)
    engine.schedule(1, EventType.NITRO_BOOSTER, 0, 3, duration=2, enabled=True)

    engine.process_next_batch(up_to_time=0)
    assert graph.vertex(3).active is True
    engine.consume_nitro_pickup(3)
    assert graph.vertex(3).active is False

    engine.process_next_batch(up_to_time=2)
    assert graph.vertex(3).active is False


def test_only_route_restoring_events_count_as_pending_recovery() -> None:
    engine = EventEngine(_event_graph())
    engine.schedule(1, EventType.OIL_SPILL, 10, 0, magnitude=1)
    assert engine.has_pending_route_recovery() is False

    engine.schedule(2, EventType.ROAD_BLOCKAGE, 11, 0, enabled=False)
    assert engine.has_pending_route_recovery() is True

