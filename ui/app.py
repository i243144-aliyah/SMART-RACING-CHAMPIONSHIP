"""Minimal Pygame application shell for Stage 1."""

from __future__ import annotations

import os


WINDOW_SIZE = (960, 540)
WINDOW_TITLE = "Smart Racing Championship"


def run_app(*, max_frames: int | None = None, headless: bool = False) -> int:
    """Run the window loop and return zero after a clean quit.

    ``max_frames`` and ``headless`` make the real initialization/render/quit
    path deterministic for smoke tests; normal launches omit both options.
    """
    if max_frames is not None and max_frames < 1:
        raise ValueError("max_frames must be at least 1 when provided")
    if headless:
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

    import pygame

    pygame.init()
    try:
        screen = pygame.display.set_mode(WINDOW_SIZE)
        pygame.display.set_caption(WINDOW_TITLE)
        clock = pygame.time.Clock()
        font = pygame.font.Font(None, 48)
        subtitle_font = pygame.font.Font(None, 28)
        frames = 0
        running = True

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

            screen.fill((15, 23, 42))
            title = font.render("Smart Racing Championship", True, (244, 196, 48))
            subtitle = subtitle_font.render(
                "Stage 1 project skeleton - close the window to quit",
                True,
                (226, 232, 240),
            )
            screen.blit(title, title.get_rect(center=(WINDOW_SIZE[0] // 2, 225)))
            screen.blit(subtitle, subtitle.get_rect(center=(WINDOW_SIZE[0] // 2, 285)))
            pygame.display.flip()

            frames += 1
            if max_frames is not None and frames >= max_frames:
                running = False
            clock.tick(60)
    finally:
        pygame.quit()

    return 0

