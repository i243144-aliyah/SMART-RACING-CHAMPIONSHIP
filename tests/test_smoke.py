"""Stage 1 skeleton smoke tests."""

from __future__ import annotations

import importlib

import pytest

from main import main
from ui.app import run_app


@pytest.mark.parametrize(
    "package_name",
    ["algorithms", "models", "engine", "generation", "ui", "data", "experiments"],
)
def test_project_packages_import(package_name: str) -> None:
    assert importlib.import_module(package_name).__name__ == package_name


def test_headless_window_initializes_and_quits_cleanly() -> None:
    assert run_app(max_frames=1, headless=True) == 0


def test_invalid_frame_limit_is_rejected() -> None:
    with pytest.raises(ValueError, match="at least 1"):
        run_app(max_frames=0, headless=True)


def test_packaged_entry_point_supports_deterministic_smoke_mode() -> None:
    assert main(("--headless-smoke",)) == 0

