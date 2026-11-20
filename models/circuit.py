"""Authoritative constructed circuit aggregate."""

from __future__ import annotations

from dataclasses import dataclass

from models.events import Event
from models.graph import TrackGraph


@dataclass(frozen=True, slots=True)
class Circuit:
    name: str
    graph: TrackGraph
    start_vertex_id: int
    finish_vertex_id: int
    initial_events: tuple[Event, ...]
    mst_edge_ids: tuple[int, ...]
    construction_seed: int
    placement_attempts: int
    opponent_main_route: tuple[int, ...] = ()
    opponent_return_route: tuple[int, ...] = ()
    opponent_fixed_detour: tuple[int, ...] = ()
    designated_shortcut_edge_id: int | None = None

