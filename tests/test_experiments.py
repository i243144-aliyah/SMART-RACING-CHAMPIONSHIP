"""Stage 8 harness and end-to-end quick-profile checks."""

from __future__ import annotations

import csv
from collections import defaultdict

import pytest

from experiments.harness import BenchmarkConfig, benchmark
from experiments.output import export_results, summarize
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


def test_summary_statistics_and_stable_metrics_are_exact() -> None:
    rows = tuple(
        {
            "algorithm": "demo",
            "case": "fixed",
            "input_size": 10,
            "run": index,
            "runtime_ns": runtime,
            "examined_edges": 20,
            "correct": True,
        }
        for index, runtime in enumerate((10, 20, 30, 40, 50), start=1)
    )

    result = summarize(rows)

    assert len(result) == 1
    assert result[0]["runs"] == 5
    assert result[0]["mean_ns"] == 30
    assert result[0]["median_ns"] == 30
    assert result[0]["stdev_ns"] == pytest.approx(15.811388300841896)
    assert result[0]["min_ns"] == 10
    assert result[0]["max_ns"] == 50
    assert result[0]["examined_edges"] == 20
    assert result[0]["correct"] is True


def test_all_five_quick_studies_export_reproducible_artifacts(tmp_path) -> None:
    config = BenchmarkConfig(seed=12345)
    studies = run_all(config, "quick")
    assert [study.number for study in studies] == [1, 2, 3, 4, 5]
    assert all(study.rows for study in studies)
    assert all(all(row["correct"] is True for row in study.rows) for study in studies)

    required_raw_fields = {
        1: {"runtime_ns", "visited_vertices", "examined_edges", "vertices", "edges"},
        2: {"runtime_ns", "expanded_vertices", "relaxed_edges", "heap_operations", "optimal_cost", "preset"},
        3: {"runtime_ns", "selected_items", "total_benefit", "dp_states", "budget"},
        4: {"runtime_ns", "heap_operations", "event_count", "live_extractions"},
        5: {"runtime_ns", "comparisons", "case", "k"},
    }
    for study in studies:
        assert required_raw_fields[study.number] <= set(study.rows[0])
        assert all(row["runtime_ns"] >= 0 for row in study.rows)
        assert all(row["examined_edges"] > row["edges"] for row in study.rows if study.number == 1 and row["algorithm"] == "DFS")
        assert all(row["runs"] == 5 for row in summarize(study.rows))

    assert {row["case"] for row in studies[0].rows} == {"sparse", "denser"}
    assert {row["algorithm"] for row in studies[0].rows} == {"BFS", "DFS"}
    assert {row["algorithm"] for row in studies[1].rows} == {"Dijkstra", "A*"}
    assert {row["case"] for row in studies[2].rows} >= {
        "supplied", "counterexample-2", "counterexample-3"
    }
    assert {row["case"] for row in studies[3].rows} == {
        "insertion", "extraction", "cancelled-extraction"
    }
    assert {row["case"] for row in studies[4].rows} == {
        "random", "sorted", "reverse", "duplicate-heavy"
    }
    assert {row["algorithm"] for row in studies[4].rows} == {
        "Merge Sort", "Quick Sort", "Heap Sort", "Top-k heap"
    }

    selection = defaultdict(dict)
    for row in studies[2].rows:
        if row["case"] == "supplied":
            selection[row["algorithm"]][row["run"]] = int(row["total_benefit"])
    assert set(selection["DP"].values()) == {48}
    assert set(selection["Greedy"].values()) == {30}

    path_costs = defaultdict(dict)
    for row in studies[1].rows:
        key = (row["case"], row["preset"], row["run"])
        path_costs[key][row["algorithm"]] = float(row["optimal_cost"])
    assert all(abs(values["Dijkstra"] - values["A*"]) <= 1e-9 for values in path_costs.values())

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
        report_text = report.read_text(encoding="utf-8")
        for heading in (
            "## Objective",
            "## Hardware/software environment",
            "## Input generation and dataset sizes",
            "## Procedure",
            "## Metrics and results",
            "### Result table",
            "## Interpretation",
            "## Theoretical complexity",
            "## Limitations",
            "## Conclusion",
        ):
            assert heading in report_text
        assert "Input sizes: `" in report_text
        with raw.open(newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        assert len(rows) >= 5
        with summary.open(newline="", encoding="utf-8") as handle:
            summary_rows = list(csv.DictReader(handle))
        assert summary_rows
        assert all(int(row["runs"]) == 5 for row in summary_rows)
        assert all(float(row["min_ns"]) <= float(row["mean_ns"]) <= float(row["max_ns"]) for row in summary_rows)
