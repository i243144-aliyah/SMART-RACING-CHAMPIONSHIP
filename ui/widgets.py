"""Small keyboard/mouse accessible Pygame controls."""

from __future__ import annotations

from dataclasses import dataclass

import pygame

from ui.theme import ACCENT, FOCUS, MUTED, PANEL_ALT, TEXT, text


@dataclass(slots=True)
class Button:
    rect: pygame.Rect
    label: str
    action: str
    enabled: bool = True

    def draw(
        self,
        surface: pygame.Surface,
        font: pygame.font.Font,
        *,
        focused: bool = False,
    ) -> None:
        fill = (55, 72, 98) if self.enabled else PANEL_ALT
        pygame.draw.rect(surface, fill, self.rect, border_radius=8)
        border = FOCUS if focused else (91, 111, 137)
        pygame.draw.rect(surface, border, self.rect, 3 if focused else 1, border_radius=8)
        text(
            surface,
            font,
            self.label,
            self.rect.center,
            color=TEXT if self.enabled else MUTED,
            anchor="center",
        )

    def contains(self, position: tuple[int, int]) -> bool:
        return self.enabled and self.rect.collidepoint(position)


def draw_focus_help(
    surface: pygame.Surface,
    font: pygame.font.Font,
    value: str,
) -> None:
    text(surface, font, value, (18, surface.get_height() - 26), color=ACCENT)
