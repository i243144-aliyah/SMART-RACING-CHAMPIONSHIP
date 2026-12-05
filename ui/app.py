"""Pygame-ce application loop for the five-screen presentation layer."""

from __future__ import annotations

import os


WINDOW_SIZE = (1280, 720)
WINDOW_TITLE = "Smart Racing Championship"
RENDER_FPS = 60


def run_app(*, max_frames: int | None = None, headless: bool = False) -> int:
    """Run the real screen manager and return zero after a clean quit.

    Rendering supplies frame duration to the current screen; the race engine
    retains its own fixed-step accumulator. ``max_frames`` and ``headless`` are
    deterministic test hooks over the same application path.
    """
    if max_frames is not None and max_frames < 1:
        raise ValueError("max_frames must be at least 1 when provided")
    if headless:
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

    import pygame

    from ui.screens import ScreenManager

    pygame.init()
    try:
        surface = pygame.display.set_mode(WINDOW_SIZE, pygame.SCALED | pygame.RESIZABLE)
        pygame.display.set_caption(WINDOW_TITLE)
        if not headless:
            # Fit small or scaled laptop screens: start maximized so the title
            # bar and close button stay visible.
            try:
                pygame.Window.from_display_module().maximize()
            except (AttributeError, pygame.error):
                pass
        manager = ScreenManager(surface)
        clock = pygame.time.Clock()
        frames = 0
        while manager.running:
            seconds = clock.tick(RENDER_FPS) / 1000.0
            for event in pygame.event.get():
                manager.handle_event(event)
            manager.update(seconds)
            manager.draw()
            pygame.display.flip()
            frames += 1
            if max_frames is not None and frames >= max_frames:
                manager.running = False
    finally:
        pygame.quit()
    return 0
