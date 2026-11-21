"""Application entry point for Smart Racing Championship."""

from __future__ import annotations

import argparse
from collections.abc import Sequence

from ui.app import run_app


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--headless-smoke",
        action="store_true",
        help="initialize, draw one frame with SDL's dummy driver, then exit",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Launch the five-screen Pygame application."""
    args = _parser().parse_args(argv)
    if args.headless_smoke:
        return run_app(max_frames=1, headless=True)
    return run_app()


if __name__ == "__main__":
    raise SystemExit(main())

