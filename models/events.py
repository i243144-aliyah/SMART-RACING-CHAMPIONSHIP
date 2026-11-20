"""Validated race-event records and exact Section 4.5 priorities."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from math import isfinite


class EventType(str, Enum):
    ROAD_BLOCKAGE = "road_blockage"
    SHORTCUT_TOGGLE = "shortcut_toggle"
    OIL_SPILL = "oil_spill"
    SPEED_RESTRICTION = "speed_restriction"
    FUEL_STATION_AVAILABILITY = "fuel_station_availability"
    NITRO_BOOSTER = "nitro_booster"


EVENT_PRIORITIES: dict[EventType, int] = {
    EventType.ROAD_BLOCKAGE: 1,
    EventType.SHORTCUT_TOGGLE: 2,
    EventType.OIL_SPILL: 3,
    EventType.SPEED_RESTRICTION: 4,
    EventType.FUEL_STATION_AVAILABILITY: 5,
    EventType.NITRO_BOOSTER: 6,
}


DEFAULT_EVENT_DURATIONS: dict[EventType, float | None] = {
    EventType.ROAD_BLOCKAGE: None,
    EventType.SHORTCUT_TOGGLE: None,
    EventType.OIL_SPILL: 20.0,
    EventType.SPEED_RESTRICTION: 15.0,
    EventType.FUEL_STATION_AVAILABILITY: 30.0,
    EventType.NITRO_BOOSTER: 25.0,
}


EDGE_EVENT_TYPES = frozenset(
    {
        EventType.ROAD_BLOCKAGE,
        EventType.SHORTCUT_TOGGLE,
        EventType.OIL_SPILL,
        EventType.SPEED_RESTRICTION,
    }
)


@dataclass(frozen=True, slots=True)
class Event:
    event_id: int
    type: EventType
    trigger_time: float
    insertion_sequence: int
    target_id: int
    duration: float | None = None
    cancelled: bool = False
    enabled: bool | None = None
    magnitude: float | None = None
    is_expiration: bool = False
    source_event_id: int | None = None
    priority: int = field(init=False)

    def __post_init__(self) -> None:
        for name, value in (
            ("event_id", self.event_id),
            ("insertion_sequence", self.insertion_sequence),
            ("target_id", self.target_id),
        ):
            if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                raise ValueError(f"{name} must be a non-negative integer")
        if not isinstance(self.type, EventType):
            raise ValueError("type must be an EventType")
        if (
            isinstance(self.trigger_time, bool)
            or not isinstance(self.trigger_time, (int, float))
            or not isfinite(float(self.trigger_time))
            or self.trigger_time < 0
        ):
            raise ValueError("trigger_time must be finite and non-negative")
        if self.duration is not None and (
            isinstance(self.duration, bool)
            or not isinstance(self.duration, (int, float))
            or not isfinite(float(self.duration))
            or self.duration <= 0
        ):
            raise ValueError("duration must be positive and finite when present")
        if self.magnitude is not None and (
            isinstance(self.magnitude, bool)
            or not isinstance(self.magnitude, (int, float))
            or not isfinite(float(self.magnitude))
            or self.magnitude <= 0
        ):
            raise ValueError("magnitude must be positive and finite when present")
        if not isinstance(self.cancelled, bool) or not isinstance(self.is_expiration, bool):
            raise ValueError("cancelled and is_expiration must be booleans")
        if self.enabled is not None and not isinstance(self.enabled, bool):
            raise ValueError("enabled must be a boolean when present")
        if self.is_expiration and self.source_event_id is None:
            raise ValueError("expiration events require source_event_id")
        object.__setattr__(self, "priority", EVENT_PRIORITIES[self.type])

    @property
    def key(self) -> tuple[float, int, int]:
        return (float(self.trigger_time), self.priority, self.insertion_sequence)
