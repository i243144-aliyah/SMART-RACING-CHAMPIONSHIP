"""Validated immutable records for race scoring and championship standings."""

from __future__ import annotations

from dataclasses import dataclass
from math import isclose, isfinite


def _non_negative_integer(name: str, value: int) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{name} must be a non-negative integer")


def _finite_non_negative(name: str, value: float) -> None:
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not isfinite(float(value))
        or value < 0
    ):
        raise ValueError(f"{name} must be finite and non-negative")


@dataclass(frozen=True, slots=True)
class RacePerformance:
    racer_id: int
    racer_name: str
    finished: bool
    laps_completed: int
    checkpoints_completed: int
    elapsed_time: float
    finish_time: float | None = None
    fastest_lap: float | None = None

    def __post_init__(self) -> None:
        _non_negative_integer("racer_id", self.racer_id)
        _non_negative_integer("laps_completed", self.laps_completed)
        _non_negative_integer("checkpoints_completed", self.checkpoints_completed)
        if not isinstance(self.racer_name, str) or not self.racer_name.strip():
            raise ValueError("racer_name must be non-empty")
        if not isinstance(self.finished, bool):
            raise ValueError("finished must be a boolean")
        _finite_non_negative("elapsed_time", self.elapsed_time)
        if self.finished:
            if self.finish_time is None:
                raise ValueError("a finished racer requires finish_time")
            _finite_non_negative("finish_time", self.finish_time)
            if not isclose(
                float(self.elapsed_time),
                float(self.finish_time),
                rel_tol=0.0,
                abs_tol=1e-9,
            ):
                raise ValueError(
                    "a finished racer's elapsed_time must equal finish_time"
                )
        elif self.finish_time is not None:
            raise ValueError("an unfinished racer cannot have finish_time")
        if self.fastest_lap is not None:
            _finite_non_negative("fastest_lap", self.fastest_lap)
            if self.fastest_lap <= 0:
                raise ValueError("fastest_lap must be positive when present")
            if self.laps_completed == 0:
                raise ValueError("fastest_lap requires at least one completed lap")
            timing_bound = (
                float(self.finish_time)
                if self.finished and self.finish_time is not None
                else float(self.elapsed_time)
            )
            if self.fastest_lap > timing_bound + 1e-9:
                raise ValueError("fastest_lap cannot exceed the racer's elapsed time")


@dataclass(frozen=True, slots=True)
class RaceAward:
    performance: RacePerformance
    ordered_position: int
    points: int
    finish_position_contribution: int


@dataclass(frozen=True, slots=True)
class ScoredRace:
    awards: tuple[RaceAward, ...]


@dataclass(frozen=True, slots=True)
class ChampionshipStanding:
    racer_id: int
    racer_name: str
    points: int
    wins: int
    sum_finish_positions: int
    best_fastest_lap: float | None
    races_entered: int

    def __post_init__(self) -> None:
        for name, value in (
            ("racer_id", self.racer_id),
            ("points", self.points),
            ("wins", self.wins),
            ("sum_finish_positions", self.sum_finish_positions),
            ("races_entered", self.races_entered),
        ):
            _non_negative_integer(name, value)
        if not isinstance(self.racer_name, str) or not self.racer_name.strip():
            raise ValueError("racer_name must be non-empty")
        if self.best_fastest_lap is not None:
            _finite_non_negative("best_fastest_lap", self.best_fastest_lap)
            if self.best_fastest_lap <= 0:
                raise ValueError("best_fastest_lap must be positive when present")
