"""Accessible high-contrast vector theme shared by all Pygame screens."""

from __future__ import annotations

import pygame


BACKGROUND = (12, 19, 34)
PANEL = (24, 35, 55)
PANEL_ALT = (31, 45, 68)
TEXT = (236, 242, 248)
MUTED = (166, 183, 201)
ACCENT = (251, 191, 36)
ACCENT_2 = (56, 189, 248)
GOOD = (74, 222, 128)
WARNING = (251, 146, 60)
DANGER = (248, 81, 73)
FOCUS = (250, 204, 21)


class Fonts:
    def __init__(self) -> None:
        self.title = pygame.font.Font(None, 44)
        self.heading = pygame.font.Font(None, 31)
        self.body = pygame.font.Font(None, 24)
        self.small = pygame.font.Font(None, 20)
        self.mono = pygame.font.Font(None, 21)


def text(
    surface: pygame.Surface,
    font: pygame.font.Font,
    value: object,
    position: tuple[int, int],
    *,
    color: tuple[int, int, int] = TEXT,
    anchor: str = "topleft",
) -> pygame.Rect:
    rendered = font.render(str(value), True, color)
    rect = rendered.get_rect()
    setattr(rect, anchor, position)
    surface.blit(rendered, rect)
    return rect


def wrap_lines(font: pygame.font.Font, value: str, width: int) -> tuple[str, ...]:
    words = value.split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = word if not current else f"{current} {word}"
        if current and font.size(candidate)[0] > width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return tuple(lines)


def panel(surface: pygame.Surface, rect: pygame.Rect, *, alternate: bool = False) -> None:
    pygame.draw.rect(surface, PANEL_ALT if alternate else PANEL, rect, border_radius=10)
    pygame.draw.rect(surface, (62, 80, 105), rect, 1, border_radius=10)
