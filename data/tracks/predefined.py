"""Three deterministic predefined circuit templates.

These are data-like templates consumed by the mandatory MST/backtracking build
pipeline. They are not the optional user-facing automatic generator.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ExtraRoadSpec:
    edge_id: int
    from_id: int
    to_id: int
    directed: bool = False
    shortcut: bool = False


@dataclass(frozen=True, slots=True)
class CircuitTemplate:
    name: str
    seed: int
    coordinates: tuple[tuple[float, float], ...]
    branch_attachments: tuple[int, ...]
    extra_roads: tuple[ExtraRoadSpec, ...]


def _harbor_coordinates() -> tuple[tuple[float, float], ...]:
    return (
        (0, 0), (10, -3), (20, -5), (30, -4), (40, 0), (50, 5),
        (60, 8), (70, 8), (80, 5), (90, 0), (100, -4), (110, 0),
        (20, 12), (50, 18), (70, 20), (90, 14), (40, -15),
        (65, -10), (15, -14), (95, -15),
    )


def _desert_coordinates() -> tuple[tuple[float, float], ...]:
    return (
        (0, 0), (9, 8), (18, -6), (27, 10), (36, -8), (45, 9),
        (54, -7), (63, 11), (72, -5), (81, 8), (90, -3), (100, 4),
        (16, 18), (39, 20), (66, 22), (85, 18), (31, -20),
        (58, -18), (8, -16), (94, -17),
    )


def _forest_coordinates() -> tuple[tuple[float, float], ...]:
    return (
        (0, 5), (8, -2), (18, -8), (29, -9), (40, -5), (50, 3),
        (57, 13), (61, 24), (58, 35), (49, 44), (38, 49), (27, 50),
        (12, 12), (35, 12), (49, 27), (39, 38), (24, -20),
        (68, 31), (7, 31), (26, 61),
    )


PREDEFINED_TEMPLATES: tuple[CircuitTemplate, ...] = (
    CircuitTemplate(
        "Harbor Loop",
        4101,
        _harbor_coordinates(),
        (2, 5, 7, 9, 4, 8, 1, 10),
        (
            ExtraRoadSpec(100, 11, 0),
            ExtraRoadSpec(101, 2, 6, True, True),
            ExtraRoadSpec(102, 6, 10, True, True),
            ExtraRoadSpec(103, 1, 5),
            ExtraRoadSpec(104, 5, 9),
            ExtraRoadSpec(105, 12, 13),
            ExtraRoadSpec(106, 17, 19),
        ),
    ),
    CircuitTemplate(
        "Desert Switchbacks",
        5202,
        _desert_coordinates(),
        (1, 4, 6, 9, 3, 7, 2, 10),
        (
            ExtraRoadSpec(100, 11, 0),
            ExtraRoadSpec(101, 1, 7, True, True),
            ExtraRoadSpec(102, 4, 10, True, True),
            ExtraRoadSpec(103, 2, 8),
            ExtraRoadSpec(104, 3, 9),
            ExtraRoadSpec(105, 14, 15),
            ExtraRoadSpec(106, 12, 17),
            ExtraRoadSpec(107, 18, 19),
        ),
    ),
    CircuitTemplate(
        "Forest Ring",
        6303,
        _forest_coordinates(),
        (2, 4, 7, 9, 5, 8, 1, 10),
        (
            ExtraRoadSpec(100, 11, 0),
            ExtraRoadSpec(101, 3, 8, True, True),
            ExtraRoadSpec(102, 5, 11, True, True),
            ExtraRoadSpec(103, 1, 6),
            ExtraRoadSpec(104, 6, 9),
            ExtraRoadSpec(105, 12, 15),
            ExtraRoadSpec(106, 13, 17),
            ExtraRoadSpec(107, 18, 19),
        ),
    ),
)
