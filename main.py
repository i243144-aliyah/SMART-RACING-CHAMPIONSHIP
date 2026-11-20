"""Application entry point for Smart Racing Championship."""

from ui.app import run_app


def main() -> int:
    """Launch the five-screen Pygame application."""
    return run_app()


if __name__ == "__main__":
    raise SystemExit(main())

