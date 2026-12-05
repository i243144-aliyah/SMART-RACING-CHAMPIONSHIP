"""Night Circuit design system shared by all Pygame screens.

Every colour has one meaning, fonts come from one family, and the helpers here
(background, panels, shadows, text) are the only place that decides how the
interface looks. The screens only read game state and call these helpers.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import pygame


# --- Colours (semantic palette) -------------------------------------------
BACKGROUND = (8, 12, 22)
BG_TOP = (15, 24, 43)
BG_BOTTOM = (6, 9, 17)
PANEL = (17, 26, 44)
PANEL_ALT = (22, 33, 56)
BORDER = (46, 64, 94)
TEXT = (233, 240, 250)
MUTED = (143, 163, 191)
ACCENT = (255, 184, 28)      # amber: titles, highlights, current choice
ACCENT_2 = (34, 211, 238)    # cyan: information, checkpoints, routes
GOOD = (52, 211, 153)        # green: fuel, success
WARNING = (251, 146, 60)     # orange: restricted roads
DANGER = (244, 63, 94)       # red: blocked roads, errors
NITRO = (167, 139, 250)      # violet: nitro
FOCUS = (255, 214, 10)

FONT_DIR = Path(__file__).resolve().parent / "assets" / "fonts"
HEADER_HEIGHT = 64


class UIFont(pygame.font.Font):
    """A font that knows how much empty space sits above its capital letters.

    Titillium Web has generous padding above its letters. Measuring it once lets
    ``text`` position text by its visible height, so every label lines up.
    """

    def __init__(self, source: object, size: int) -> None:
        super().__init__(source, size)
        bounds = self.render("H", True, (255, 255, 255)).get_bounding_rect()
        self.cap_top = bounds.top
        self.cap_height = bounds.height


def _load(file_name: str, size: int) -> UIFont:
    path = FONT_DIR / file_name
    try:
        return UIFont(str(path), size)
    except (FileNotFoundError, OSError, pygame.error):
        # Safe fallback so the game still runs if the font files are missing.
        return UIFont(None, int(size * 1.15))


class Fonts:
    def __init__(self) -> None:
        self.title = _load("TitilliumWeb-Bold.ttf", 38)
        self.heading = _load("TitilliumWeb-SemiBold.ttf", 26)
        self.body = _load("TitilliumWeb-SemiBold.ttf", 19)
        self.small = _load("TitilliumWeb-Regular.ttf", 16)
        self.mono = _load("TitilliumWeb-Regular.ttf", 17)
        self.big = _load("TitilliumWeb-Bold.ttf", 54)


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
    cap_top = getattr(font, "cap_top", None)
    if cap_top is not None:
        cap_height = font.cap_height
        if anchor.startswith("top") or anchor == "midtop":
            rect.y -= cap_top - 1
        elif anchor.startswith("bottom") or anchor == "midbottom":
            rect.y += rect.height - cap_top - cap_height
        else:
            rect.y -= cap_top + cap_height / 2 - rect.height / 2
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


# --- Background ------------------------------------------------------------
_background_cache: dict[tuple[int, int], pygame.Surface] = {}


def _build_background(width: int, height: int) -> pygame.Surface:
    surface = pygame.Surface((width, height))
    for y in range(height):
        mix = y / max(1, height - 1)
        color = tuple(
            int(BG_TOP[i] + (BG_BOTTOM[i] - BG_TOP[i]) * mix) for i in range(3)
        )
        pygame.draw.line(surface, color, (0, y), (width, y))
    dot = (28, 40, 64)
    for gy in range(HEADER_HEIGHT + 16, height, 32):
        for gx in range(16, width, 32):
            surface.fill(dot, (gx, gy, 2, 2))
    header = pygame.Surface((width, HEADER_HEIGHT), pygame.SRCALPHA)
    header.fill((4, 7, 14, 175))
    surface.blit(header, (0, 0))
    pygame.draw.line(surface, BORDER, (0, HEADER_HEIGHT), (width, HEADER_HEIGHT))
    pygame.draw.rect(surface, ACCENT, (20, HEADER_HEIGHT - 2, 76, 3), border_radius=2)
    return surface


def draw_background(surface: pygame.Surface) -> None:
    key = surface.get_size()
    if key not in _background_cache:
        _background_cache[key] = _build_background(*key)
    surface.blit(_background_cache[key], (0, 0))


# --- Panels ----------------------------------------------------------------
@lru_cache(maxsize=64)
def _shadow(width: int, height: int, radius: int, blur: int) -> pygame.Surface:
    pad = blur * 2
    surf = pygame.Surface((width + pad * 2, height + pad * 2), pygame.SRCALPHA)
    for i in range(blur, 0, -1):
        alpha = int(78 * (1 - i / (blur + 1)) ** 2)
        rect = pygame.Rect(pad - i, pad - i, width + 2 * i, height + 2 * i)
        pygame.draw.rect(surf, (0, 0, 0, alpha), rect, border_radius=radius + i)
    return surf


def panel(surface: pygame.Surface, rect: pygame.Rect, *, alternate: bool = False) -> None:
    blur = 10
    surface.blit(_shadow(rect.width, rect.height, 12, blur), (rect.x - blur * 2, rect.y - blur * 2 + 6))
    pygame.draw.rect(surface, PANEL_ALT if alternate else PANEL, rect, border_radius=12)
    pygame.draw.rect(surface, BORDER, rect, 1, border_radius=12)
    pygame.draw.line(
        surface, (66, 90, 130), (rect.x + 14, rect.y + 1), (rect.right - 14, rect.y + 1)
    )


@lru_cache(maxsize=128)
def _gradient(width: int, height: int, top: tuple, bottom: tuple, radius: int) -> pygame.Surface:
    surf = pygame.Surface((width, height), pygame.SRCALPHA)
    for y in range(height):
        mix = y / max(1, height - 1)
        color = tuple(int(top[i] + (bottom[i] - top[i]) * mix) for i in range(3))
        pygame.draw.line(surf, color, (0, y), (width, y))
    mask = pygame.Surface((width, height), pygame.SRCALPHA)
    pygame.draw.rect(mask, (255, 255, 255, 255), mask.get_rect(), border_radius=radius)
    surf.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    return surf


def gradient_rect(
    surface: pygame.Surface,
    rect: pygame.Rect,
    top: tuple[int, int, int],
    bottom: tuple[int, int, int],
    radius: int = 9,
) -> None:
    """Fill a rounded rectangle with a smooth top-to-bottom colour fade."""
    surface.blit(_gradient(rect.width, rect.height, tuple(top), tuple(bottom), radius), rect.topleft)