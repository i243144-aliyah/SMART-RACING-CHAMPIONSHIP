"""Frozen fuel and nitro rules shared by routing, simulation, and planning."""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite

from models.graph import Edge


@dataclass(frozen=True, slots=True)
class ResourceRules:
    fuel_capacity: float = 100.0
    fuel_difficulty_step: float = 0.1
    max_fuel_purchase: float = 40.0
    fuel_stop_time: float = 5.0
    nitro_capacity: int = 3
    nitro_speed_multiplier: float = 1.5
    nitro_duration: float = 4.0
    nitro_fuel_multiplier: float = 2.0

    def __post_init__(self) -> None:
        positive_values = (
            ("fuel_capacity", self.fuel_capacity),
            ("max_fuel_purchase", self.max_fuel_purchase),
            ("fuel_stop_time", self.fuel_stop_time),
            ("nitro_speed_multiplier", self.nitro_speed_multiplier),
            ("nitro_duration", self.nitro_duration),
            ("nitro_fuel_multiplier", self.nitro_fuel_multiplier),
        )
        for name, value in positive_values:
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not isfinite(float(value))
                or value <= 0
            ):
                raise ValueError(f"{name} must be a positive finite number")
        if (
            isinstance(self.fuel_difficulty_step, bool)
            or not isinstance(self.fuel_difficulty_step, (int, float))
            or not isfinite(float(self.fuel_difficulty_step))
            or self.fuel_difficulty_step < 0
        ):
            raise ValueError("fuel_difficulty_step must be finite and non-negative")
        if (
            isinstance(self.nitro_capacity, bool)
            or not isinstance(self.nitro_capacity, int)
            or self.nitro_capacity < 0
        ):
            raise ValueError("nitro_capacity must be a non-negative integer")
        if self.nitro_speed_multiplier < 1:
            raise ValueError("nitro_speed_multiplier must be at least 1")
        if self.nitro_fuel_multiplier < 1:
            raise ValueError("nitro_fuel_multiplier must be at least 1")


DEFAULT_RESOURCE_RULES = ResourceRules()


def edge_fuel_required(
    edge: Edge, rules: ResourceRules = DEFAULT_RESOURCE_RULES
) -> float:
    """Return base edge fuel after the Section 4.3 difficulty multiplier."""
    effective_difficulty = min(5, edge.difficulty + edge.difficulty_modifier)
    multiplier = 1.0 + rules.fuel_difficulty_step * (effective_difficulty - 1)
    return float(edge.fuel_cost) * multiplier

