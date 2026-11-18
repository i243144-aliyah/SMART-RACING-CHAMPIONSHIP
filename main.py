"""Application entry point for Smart Racing Championship."""

from ui.app import run_app


def main() -> int:
    """Launch the Stage 1 application shell."""
    return run_app()


if __name__ == "__main__":
    raise SystemExit(main())

