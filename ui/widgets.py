"""Small keyboard/mouse accessible Pygame controls."""

from __future__ import annotations

from dataclasses import dataclass

import pygame

from ui.theme import ACCENT_2, BORDER, FOCUS, MUTED, TEXT, gradient_rect, text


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
        hover = self.enabled and self.rect.collidepoint(pygame.mouse.get_pos())
        if not self.enabled:
            top_color, bottom_color = (22, 31, 49), (16, 23, 38)
        elif hover:
            top_color, bottom_color = (58, 82, 124), (36, 52, 86)
        else:
            top_color, bottom_color = (43, 61, 96), (27, 40, 66)
        gradient_rect(surface, self.rect, top_color, bottom_color, 9)
        if focused:
            pygame.draw.rect(surface, FOCUS, self.rect, 2, border_radius=9)
            pygame.draw.rect(surface, (120, 98, 12), self.rect.inflate(6, 6), 1, border_radius=11)
        else:
            edge = ACCENT_2 if hover else BORDER
            pygame.draw.rect(surface, edge, self.rect, 1, border_radius=9)
        text(
            surface,
            font,
            self.label,
            self.rect.center,
            color=TEXT if self.enabled else (95, 110, 134),
            anchor="center",
        )

    def contains(self, position: tuple[int, int]) -> bool:
        return self.enabled and self.rect.collidepoint(position)


def draw_focus_help(
    surface: pygame.Surface,
    font: pygame.font.Font,
    value: str,
) -> None:
    """Footer bar with the keyboard hints for the current screen."""
    height = 26
    bar = pygame.Rect(0, surface.get_height() - height, surface.get_width(), height)
    shade = pygame.Surface(bar.size, pygame.SRCALPHA)
    shade.fill((4, 7, 14, 215))
    surface.blit(shade, bar)
    pygame.draw.line(surface, BORDER, bar.topleft, bar.topright)
    text(surface, font, value, (18, bar.centery), color=MUTED, anchor="midleft")