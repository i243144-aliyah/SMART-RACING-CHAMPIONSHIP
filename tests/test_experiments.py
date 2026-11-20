"""Stage 8 harness and end-to-end quick-profile checks."""

from __future__ import annotations

import csv

import pytest

from experiments.harness import BenchmarkConfig, benchmark
from experiments.output import export_results
from experiments.studies import run_all


def test_benchmark_enforces_repetitions_and_keeps_setup_outside_operation() -> None:
    with pytest.raises(ValueError, match="five"):
        BenchmarkConfig(measured_runs=4)
    setup_calls = 0

    def setup() -> int:
        nonlocal setup_calls
        setup_calls += 1
        return setup_calls

    samples = benchmark(lambda value: value * 2, BenchmarkConfig(), setup=setup)
    assert len(samples) == 5
    assert setup_calls == 6
    assert [sample.run for sample in samples] == [1, 2, 3, 4, 5]
    assert all(sample.runtime_ns >= 0 for sample in samples)


def test_all_five_quick_studies_export_reproducible_artifacts(tmp_path) -> None:
    config = BenchmarkConfig(seed=12345)
    studies = run_all(config, "quick")
    assert [study.number for study in studies] == [1, 2, 3, 4, 5]
    assert all(study.rows for study in studies)
    assert all(all(row["correct"] is True for row in study.rows) for study in studies)

    paths = export_results(studies, tmp_path, config, "quick")
    assert len(paths) == 23
    for number in range(1, 6):
        raw = tmp_path / f"{number:02d}_raw.csv"
        summary = tmp_path / f"{number:02d}_summary.csv"
        chart = tmp_path / f"{number:02d}_runtime.png"
        report = tmp_path / f"{number:02d}_report.md"
        assert raw.stat().st_size > 0
        assert summary.stat().st_size > 0
        assert chart.stat().st_size > 0
        assert "## Limitations" in report.read_text(encoding="utf-8")
        with raw.open(newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        assert len(rows) >= 5
