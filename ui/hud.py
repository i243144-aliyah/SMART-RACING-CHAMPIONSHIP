"""Racing-screen HUD: racer cards with fuel and nitro gauges plus a live event log.

Read-only: it draws values taken from the race snapshot and the engine rules.
"""

from __future__ import annotations

import pygame

from models.events import Event, EventType
from models.race import RaceSnapshot, RacerSnapshot
from ui.rendering import CAR_COLORS, OIL, SHORTCUT
from ui.theme import (
    ACCENT,
    ACCENT_2,
    BORDER,
    DANGER,
    GOOD,
    MUTED,
    NITRO,
    TEXT,
    WARNING,
    Fonts,
    gradient_rect,
    panel,
    text,
    wrap_lines,
)


def describe_event(event: Event | None, event_id: int) -> tuple[str, tuple[int, int, int]]:
    """Plain-language text and colour for one fired event."""
    if event is None:
        return "Temporary effect expired", MUTED
    target = event.target_id
    if event.type is EventType.ROAD_BLOCKAGE:
        return f"Road {target} blocked", DANGER
    if event.type is EventType.SHORTCUT_TOGGLE:
        state = "closed" if event.enabled is False else "toggled"
        return f"Shortcut {target} {state}", SHORTCUT
    if event.type is EventType.OIL_SPILL:
        return f"Oil spill on road {target}", OIL
    if event.type is EventType.SPEED_RESTRICTION:
        return f"Speed limit on road {target}", WARNING
    if event.type is EventType.FUEL_STATION_AVAILABILITY:
        state = "closed" if event.enabled is False else "open"
        return f"Fuel station {target} {state}", GOOD
    return f"Nitro pickup {target} active", NITRO


def event_log(snapshot: RaceSnapshot, known: dict[int, Event], limit: int) -> list[tuple[float, str, tuple[int, int, int]]]:
    """Newest-first list of (time, message, colour) built from all fired batches."""
    entries: list[tuple[float, str, tuple[int, int, int]]] = []
    for trigger, event_ids in snapshot.event_batches:
        for event_id in event_ids:
            message, color = describe_event(known.get(event_id), event_id)
            entries.append((trigger, message, color))
    return list(reversed(entries))[:limit]


def draw_fuel_bar(surface: pygame.Surface, rect: pygame.Rect, fraction: float) -> None:
    fraction = max(0.0, min(1.0, fraction))
    pygame.draw.rect(surface, (9, 14, 26), rect, border_radius=rect.height // 2)
    if fraction > 0:
        fill = pygame.Rect(rect.x, rect.y, max(rect.height, int(rect.width * fraction)), rect.height)
        top, bottom = (
            ((248, 113, 113), (190, 50, 70)) if fraction < 0.25
            else ((251, 191, 36), (217, 119, 6)) if fraction < 0.5
            else ((74, 222, 128), (22, 163, 74))
        )
        gradient_rect(surface, fill, top, bottom, rect.height // 2)
    pygame.draw.rect(surface, BORDER, rect, 1, border_radius=rect.height // 2)


def draw_nitro_pips(surface: pygame.Surface, origin: tuple[int, int], charges: int, capacity: int, active: bool) -> None:
    for index in range(capacity):
        pip = pygame.Rect(origin[0] + index * 22, origin[1], 18, 8)
        filled = index < charges
        pygame.draw.rect(surface, (9, 14, 26), pip, border_radius=4)
        if filled:
            gradient_rect(surface, pip, (196, 181, 253) if active else (167, 139, 250), (124, 58, 237), 4)
        pygame.draw.rect(surface, NITRO if filled else BORDER, pip, 1, border_radius=4)


def _status(racer: RacerSnapshot, laps: int) -> tuple[str, tuple[int, int, int]]:
    if racer.finished:
        return "FINISHED", GOOD
    if racer.dnf:
        return "DNF", DANGER
    if racer.stop_time_remaining > 0:
        return f"REFUEL {racer.stop_time_remaining:.1f}s", GOOD
    if racer.waiting_for_route:
        return "WAITING FOR ROUTE", WARNING
    return f"L{min(racer.lap + 1, laps)}/{laps}  CP{racer.next_checkpoint_index}", MUTED


def draw_racer_card(surface: pygame.Surface, fonts: Fonts, rect: pygame.Rect, racer: RacerSnapshot, rules, laps: int) -> None:
    color = CAR_COLORS[racer.id % len(CAR_COLORS)]
    is_player = racer.id == 0
    pygame.draw.rect(surface, (14, 22, 38) if not is_player else (18, 30, 52), rect, border_radius=9)
    pygame.draw.rect(surface, ACCENT_2 if is_player else BORDER, rect, 1, border_radius=9)
    pygame.draw.rect(surface, color, (rect.x, rect.y + 6, 4, rect.height - 12), border_radius=2)
    name = racer.name + ("  (YOU)" if is_player else "")
    text(surface, fonts.body, name, (rect.x + 14, rect.y + 5), color=TEXT)
    status, status_color = _status(racer, laps)
    text(surface, fonts.small, status, (rect.right - 10, rect.y + 6), color=status_color, anchor="topright")

    text(surface, fonts.small, "FUEL", (rect.x + 14, rect.y + 31), color=MUTED, anchor="midleft")
    bar = pygame.Rect(rect.x + 68, rect.y + 27, rect.width - 68 - 66, 9)
    draw_fuel_bar(surface, bar, racer.fuel / rules.fuel_capacity)
    text(surface, fonts.small, f"{racer.fuel:4.0f}/{rules.fuel_capacity:.0f}", (rect.right - 10, rect.y + 31), color=TEXT, anchor="midright")

    text(surface, fonts.small, "NITRO", (rect.x + 14, rect.y + 47), color=MUTED, anchor="midleft")
    active = racer.nitro_seconds_remaining > 0
    draw_nitro_pips(surface, (rect.x + 68, rect.y + 43), racer.nitro_charges, rules.nitro_capacity, active)
    if active:
        text(surface, fonts.small, f"BOOST {racer.nitro_seconds_remaining:.1f}s", (rect.right - 10, rect.y + 47), color=NITRO, anchor="midright")


def draw_race_panel(
    surface: pygame.Surface,
    fonts: Fonts,
    rect: pygame.Rect,
    engine,
    snapshot: RaceSnapshot,
    circuit,
    feedback: str,
) -> None:
    panel(surface, rect, alternate=True)
    text(surface, fonts.heading, circuit.name, (rect.x + 14, rect.y + 10), color=ACCENT_2)
    player = snapshot.racers[0]
    laps = engine.config.laps
    text(surface, fonts.body, f"TIME  {snapshot.simulation_time:6.2f}s", (rect.x + 14, rect.y + 40), color=TEXT)
    text(surface, fonts.body, f"LAP  {min(player.lap + 1, laps)} / {laps}", (rect.right - 14, rect.y + 40), color=ACCENT, anchor="topright")

    y = rect.y + 68
    for racer in snapshot.racers:
        draw_racer_card(surface, fonts, pygame.Rect(rect.x + 10, y, rect.width - 20, 57), racer, engine.rules, laps)
        y += 60

    text(surface, fonts.small, "EVENTS", (rect.x + 14, y + 2), color=MUTED)
    known = {event.event_id: event for event in circuit.initial_events}
    entries = event_log(snapshot, known, 3)
    log_y = y + 22
    if not entries:
        text(surface, fonts.small, "No events yet", (rect.x + 14, log_y), color=MUTED)
    for trigger, message, color in entries:
        pygame.draw.circle(surface, color, (rect.x + 20, log_y + 8), 4)
        text(surface, fonts.small, f"{trigger:5.1f}s", (rect.x + 32, log_y), color=MUTED)
        text(surface, fonts.small, message, (rect.x + 80, log_y), color=TEXT)
        log_y += 19
    if feedback:
        lines = wrap_lines(fonts.small, feedback, rect.width - 28)[:2]
        fy = rect.bottom - 12 - 17 * len(lines)
        for line in lines:
            text(surface, fonts.small, line, (rect.x + 14, fy), color=ACCENT)
            fy += 17