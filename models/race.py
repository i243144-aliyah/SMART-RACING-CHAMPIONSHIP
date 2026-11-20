"""Authoritative race configuration, commands, mutable state, and snapshots."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from math import isfinite


class StrategyType(str, Enum):
    HUMAN = "human"
    FIXED_MAIN = "fixed_main"
    SHORTCUT_FIRST = "shortcut_first"
    MINIMUM_DISTANCE = "minimum_distance"


class RaceCommandType(str, Enum):
    SET_ROUTE = "set_route"
    ACTIVATE_NITRO = "activate_nitro"
    REFUEL = "refuel"
    REPLAN = "replan"


@dataclass(frozen=True, slots=True)
class RaceConfig:
    laps: int = 2
    fixed_dt: float = 1.0 / 60.0
    time_limit: float = 480.0
    initial_nitro_charges: int = 1
    auto_route_human: bool = True

    def __post_init__(self) -> None:
        if self.laps not in {2, 3}:
            raise ValueError("laps must be 2 or 3")
        for name, value in (("fixed_dt", self.fixed_dt), ("time_limit", self.time_limit)):
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not isfinite(float(value))
                or value <= 0
            ):
                raise ValueError(f"{name} must be positive and finite")
        if (
            isinstance(self.initial_nitro_charges, bool)
            or not isinstance(self.initial_nitro_charges, int)
            or self.initial_nitro_charges < 0
        ):
            raise ValueError("initial_nitro_charges must be a non-negative integer")
        if not isinstance(self.auto_route_human, bool):
            raise ValueError("auto_route_human must be a boolean")


@dataclass(frozen=True, slots=True)
class RaceCommand:
    racer_id: int
    type: RaceCommandType
    trigger_time: float
    insertion_sequence: int
    edge_ids: tuple[int, ...] = ()
    fuel_amount: float = 0.0

    def __post_init__(self) -> None:
        for name, value in (
            ("racer_id", self.racer_id),
            ("insertion_sequence", self.insertion_sequence),
        ):
            if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                raise ValueError(f"{name} must be a non-negative integer")
        if not isinstance(self.type, RaceCommandType):
            raise ValueError("type must be a RaceCommandType")
        if (
            isinstance(self.trigger_time, bool)
            or not isinstance(self.trigger_time, (int, float))
            or not isfinite(float(self.trigger_time))
            or self.trigger_time < 0
        ):
            raise ValueError("trigger_time must be finite and non-negative")
        if (
            isinstance(self.fuel_amount, bool)
            or not isinstance(self.fuel_amount, (int, float))
            or not isfinite(float(self.fuel_amount))
            or self.fuel_amount < 0
        ):
            raise ValueError("fuel_amount must be finite and non-negative")

    @property
    def key(self) -> tuple[float, int]:
        return float(self.trigger_time), self.insertion_sequence


@dataclass(slots=True)
class RacerState:
    id: int
    name: str
    is_human: bool
    strategy: StrategyType
    current_vertex_id: int
    fuel: float
    nitro_charges: int
    current_edge_id: int | None = None
    edge_from_id: int | None = None
    edge_to_id: int | None = None
    edge_progress: float = 0.0
    edge_elapsed: float = 0.0
    edge_travel_time: float = 0.0
    edge_nitro_start: float = 0.0
    edge_nitro_used: float = 0.0
    edge_nitro_end: float = 0.0
    selected_route: tuple[int, ...] = ()
    lap: int = 0
    next_checkpoint_index: int = 0
    returning_to_start: bool = False
    elapsed_time: float = 0.0
    lap_start_time: float = 0.0
    fastest_lap: float | None = None
    finish_time: float | None = None
    finished: bool = False
    dnf: bool = False
    dnf_reason: str | None = None
    nitro_seconds_remaining: float = 0.0
    stop_time_remaining: float = 0.0
    waiting_for_route: bool = False
    used_shortcut_lap: int = -1
    last_command_error: str | None = None


@dataclass(frozen=True, slots=True)
class RacerSnapshot:
    id: int
    name: str
    strategy: StrategyType
    current_vertex_id: int
    current_edge_id: int | None
    edge_progress: float
    selected_route: tuple[int, ...]
    fuel: float
    nitro_charges: int
    nitro_seconds_remaining: float
    lap: int
    next_checkpoint_index: int
    returning_to_start: bool
    elapsed_time: float
    fastest_lap: float | None
    finish_time: float | None
    finished: bool
    dnf: bool
    dnf_reason: str | None
    waiting_for_route: bool
    stop_time_remaining: float


@dataclass(frozen=True, slots=True)
class RaceSnapshot:
    simulation_time: float
    tick: int
    complete: bool
    racers: tuple[RacerSnapshot, ...]
    finish_order: tuple[int, ...]
    event_batches: tuple[tuple[float, tuple[int, ...]], ...]

