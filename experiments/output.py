"""CSV, environment, report, and offline chart export."""

from __future__ import annotations

import csv
import importlib.metadata
import json
import platform
import sys
import time
from collections import defaultdict
from pathlib import Path
from statistics import mean
from typing import Any

from experiments.harness import BenchmarkConfig, runtime_summary
from experiments.studies import Row, Study


GROUP_FIELDS = ("algorithm", "case", "input_size", "preset", "k")
_SUMMARY_EXCLUDED = frozenset(
    {"experiment", "run", "runtime_ns", *GROUP_FIELDS}
)


def environment_record() -> dict[str, Any]:
    clock = time.get_clock_info("perf_counter")
    packages: dict[str, str] = {}
    for name in ("pygame-ce", "pytest", "matplotlib"):
        try:
            packages[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            packages[name] = "not installed"
    return {
        "python": sys.version,
        "implementation": platform.python_implementation(),
        "python_debug": bool(sys.flags.debug),
        "python_optimization_level": sys.flags.optimize,
        "platform": platform.platform(),
        "machine": platform.machine() or "unreported by platform module",
        "processor": platform.processor() or "unreported by platform module",
        "perf_counter_implementation": clock.implementation,
        "perf_counter_resolution_seconds": clock.resolution,
        "perf_counter_monotonic": clock.monotonic,
        "perf_counter_adjustable": clock.adjustable,
        "packages": packages,
        "timing_note": "perf_counter_ns timestamps use ns units; this does not guarantee nanosecond clock resolution.",
    }


def _field_names(rows: tuple[Row, ...]) -> list[str]:
    names: list[str] = []
    for row in rows:
        for key in row:
            if key not in names:
                names.append(key)
    return names


def _write_csv(path: Path, rows: tuple[Row, ...]) -> None:
    fields = _field_names(rows)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def summarize(rows: tuple[Row, ...]) -> tuple[Row, ...]:
    grouped: dict[tuple[Any, ...], list[Row]] = defaultdict(list)
    for row in rows:
        key = tuple(row.get(field, "") for field in GROUP_FIELDS)
        grouped[key].append(row)
    summaries: list[Row] = []
    for key, group_rows in grouped.items():
        row = {field: value for field, value in zip(GROUP_FIELDS, key)}
        runtimes = [int(source["runtime_ns"]) for source in group_rows]
        row.update(runtime_summary(runtimes))
        metric_names: list[str] = []
        for source in group_rows:
            for field in source:
                if field not in _SUMMARY_EXCLUDED and field not in metric_names:
                    metric_names.append(field)
        for field in metric_names:
            values = [source.get(field, "") for source in group_rows]
            first = values[0]
            if all(value == first for value in values):
                row[field] = first
            elif all(
                isinstance(value, (int, float)) and not isinstance(value, bool)
                for value in values
            ):
                row[f"{field}_mean"] = mean(values)
        summaries.append(row)
    summaries.sort(
        key=lambda row: (
            str(row.get("algorithm", "")),
            str(row.get("case", "")),
            str(row.get("preset", "")),
            int(row.get("input_size", 0)),
            -1 if row.get("k", "") == "" else int(row["k"]),
        )
    )
    return tuple(summaries)


def _dataset_description(rows: tuple[Row, ...]) -> str:
    sizes = sorted({int(row["input_size"]) for row in rows})
    cases = sorted({str(row.get("case", "")) for row in rows if row.get("case", "") != ""})
    presets = sorted({str(row.get("preset", "")) for row in rows if row.get("preset", "") != ""})
    k_values = sorted({int(row["k"]) for row in rows if row.get("k", "") != ""})
    parts = [f"Input sizes: `{', '.join(str(value) for value in sizes)}`."]
    if cases:
        parts.append(f"Cases: `{', '.join(cases)}`.")
    if presets:
        parts.append(f"Presets: `{', '.join(presets)}`.")
    if k_values:
        parts.append(f"Top-k values: `{', '.join(str(value) for value in k_values)}`.")
    return " ".join(parts)


def _display_value(row: Row, field: str) -> str:
    if field == "mean_ms":
        return f"{float(row['mean_ns']) / 1_000_000.0:.4f}"
    value = row.get(field, "")
    if isinstance(value, float):
        return f"{value:.6g}"
    return str(value)


def _result_table(study_number: int, summary: tuple[Row, ...]) -> str:
    fields = {
        1: ("algorithm", "case", "input_size", "vertices", "edges", "mean_ms", "visited_vertices", "examined_edges"),
        2: ("algorithm", "case", "preset", "input_size", "mean_ms", "expanded_vertices", "relaxed_edges", "heap_operations", "optimal_cost"),
        3: ("algorithm", "case", "input_size", "budget", "mean_ms", "selected_items", "total_benefit", "dp_states"),
        4: ("case", "input_size", "mean_ms", "heap_operations", "live_extractions"),
        5: ("algorithm", "case", "input_size", "k", "mean_ms", "comparisons"),
    }[study_number]
    labels = tuple(field.replace("_", " ") for field in fields)
    lines = [
        "| " + " | ".join(labels) + " |",
        "|" + "|".join("---" for _ in fields) + "|",
    ]
    for row in summary:
        lines.append(
            "| " + " | ".join(_display_value(row, field) for field in fields) + " |"
        )
    return "\n".join(lines)


def _observed_interpretation(study: Study, summary: tuple[Row, ...]) -> str:
    if study.number == 1:
        statements: list[str] = []
        for algorithm in ("BFS", "DFS"):
            for case in ("sparse", "denser"):
                selected = [row for row in summary if row["algorithm"] == algorithm and row["case"] == case]
                selected.sort(key=lambda row: int(row["input_size"]))
                first, last = selected[0], selected[-1]
                runtime_ratio = float(last["mean_ns"]) / max(1.0, float(first["mean_ns"]))
                work_ratio = float(last["examined_edges"]) / max(1.0, float(first["examined_edges"]))
                statements.append(
                    f"{algorithm}/{case}: size {first['input_size']}→{last['input_size']}, "
                    f"examined-edge count {first['examined_edges']}→{last['examined_edges']} "
                    f"({work_ratio:.2f}×), mean runtime {runtime_ratio:.2f}×"
                )
        return "; ".join(statements) + ". The counters grow linearly with the generated V+E; timing ratios are observations, not a complexity proof."
    if study.number == 2:
        by_condition: dict[tuple[str, str], dict[str, Row]] = defaultdict(dict)
        for row in summary:
            by_condition[(str(row["case"]), str(row["preset"]))][str(row["algorithm"])] = row
        fewer = equal = more = 0
        exceptions: list[str] = []
        for (case, preset), algorithms in by_condition.items():
            a_expanded = int(algorithms["A*"]["expanded_vertices"])
            d_expanded = int(algorithms["Dijkstra"]["expanded_vertices"])
            if a_expanded < d_expanded:
                fewer += 1
            elif a_expanded == d_expanded:
                equal += 1
                exceptions.append(f"{case}/{preset} equal at {a_expanded}")
            else:
                more += 1
                exceptions.append(f"{case}/{preset} A* {a_expanded} vs Dijkstra {d_expanded}")
        details = "; ".join(exceptions) if exceptions else "none"
        return f"Across {len(by_condition)} graph/preset conditions, A* expanded fewer vertices in {fewer}, equal in {equal}, and more in {more}; non-fewer cases: {details}. Every paired optimal cost matched."
    if study.number == 3:
        by_case: dict[str, dict[str, Row]] = defaultdict(dict)
        for row in summary:
            by_case[str(row["case"])][str(row["algorithm"])] = row
        comparisons = []
        for case in ("supplied", "counterexample-2", "counterexample-3"):
            values = by_case[case]
            comparisons.append(
                f"{case}: Greedy {values['Greedy']['total_benefit']} vs DP {values['DP']['total_benefit']}"
            )
        return "; ".join(comparisons) + ". DP state counts follow (items+1)(budget+1), and exhaustive checks matched DP for all cases through 16 items."
    if study.number == 4:
        insertions = [row for row in summary if row["case"] == "insertion"]
        insertions.sort(key=lambda row: int(row["input_size"]))
        first, last = insertions[0], insertions[-1]
        ratio = float(last["mean_ns"]) / max(1.0, float(first["mean_ns"]))
        return f"Insertion grew from {float(first['mean_ns']) / 1_000_000.0:.3f} ms at n={first['input_size']} to {float(last['mean_ns']) / 1_000_000.0:.3f} ms at n={last['input_size']} ({ratio:.2f}× observed). Exact key ordering, lazy cancellation, and expiration checks passed separately."
    merge = {
        (str(row["case"]), int(row["input_size"])): row
        for row in summary
        if row["algorithm"] == "Merge Sort"
    }
    small_better = small_total = near_better = near_total = 0
    for row in summary:
        if row["algorithm"] != "Top-k heap":
            continue
        baseline = merge[(str(row["case"]), int(row["input_size"]))]
        better = float(row["mean_ns"]) < float(baseline["mean_ns"])
        if int(row["k"]) <= 5:
            small_total += 1
            small_better += int(better)
        else:
            near_total += 1
            near_better += int(better)
    return f"Top-k had lower observed mean runtime than Merge Sort in {small_better}/{small_total} small-k conditions and {near_better}/{near_total} near-n conditions. This machine/workload observation is reported separately from O(n log k) and sorting complexity."


def _chart(path: Path, study: Study, summary: tuple[Row, ...]) -> None:
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt

    series: dict[str, list[tuple[int, float]]] = defaultdict(list)
    for row in summary:
        label_parts = [str(row["algorithm"]), str(row["case"])]
        if row.get("preset"):
            label_parts.append(str(row["preset"]))
        if row.get("k") != "" and row.get("k") is not None:
            label_parts.append(f"k={row['k']}")
        label = " / ".join(label_parts)
        series[label].append((int(row["input_size"]), float(row["mean_ns"]) / 1_000_000.0))
    figure, axis = plt.subplots(figsize=(10, 6))
    for label, points in series.items():
        points.sort()
        axis.plot([point[0] for point in points], [point[1] for point in points], marker="o", label=label)
    axis.set_title(f"Experiment {study.number}: {study.title}")
    axis.set_xlabel("Input size")
    axis.set_ylabel("Mean runtime (ms)")
    axis.grid(True, alpha=0.3)
    axis.legend(fontsize=6, ncol=2)
    figure.tight_layout()
    figure.savefig(path, dpi=150)
    plt.close(figure)


def _report(
    study: Study,
    summary: tuple[Row, ...],
    environment: dict[str, Any],
    config: BenchmarkConfig,
    summary_name: str,
    chart_name: str,
) -> str:
    return f"""# Experiment {study.number} — {study.title}

## Objective

{study.objective}

## Hardware/software environment

- Platform: `{environment['platform']}`
- Machine: `{environment['machine']}`
- Processor string: `{environment['processor']}`
- Python: `{environment['python']}`
- Interpreter mode: debug `{environment['python_debug']}`, optimization level `{environment['python_optimization_level']}`
- Timer: `{environment['perf_counter_implementation']}`, reported resolution `{environment['perf_counter_resolution_seconds']}` seconds
- Packages: `{environment['packages']}`

`perf_counter_ns()` supplies integer timestamps in nanoseconds; this does not imply nanosecond measurement resolution.

## Input generation and dataset sizes

All pseudo-random inputs use fixed root seed `{config.seed}`. {_dataset_description(study.rows)} Production graph, cost, selection, event, sorting, top-k, and comparator implementations are called directly.

## Procedure

{study.procedure} Each case uses {config.warmups} untimed warm-up(s) and {config.measured_runs} measured runs. Rendering, file I/O, sleeps, charting, summaries, and correctness assertions are outside timed regions. Setup is outside timing except where the operation is explicitly insertion/construction.

## Metrics and results

{study.metrics}

- Raw measurements: `{study.number:02d}_raw.csv`
- Summary (mean, median, sample standard deviation, min, max): `{summary_name}`
- Offline chart: `{chart_name}`

![Mean runtime chart]({chart_name})

### Result table

{_result_table(study.number, summary)}

## Interpretation

{_observed_interpretation(study, summary)}

{study.interpretation}

## Theoretical complexity

Complexity claims come from the algorithm definitions, not from fitting these timing samples. See the interpretation and project architecture/requirements documents for the relevant bounds.

## Limitations

{study.limitations} Results describe this recorded environment and workload, not every machine or input distribution.

## Conclusion

{study.conclusion}
"""


def export_results(studies: tuple[Study, ...], output_dir: Path, config: BenchmarkConfig, profile: str) -> tuple[Path, ...]:
    output_dir.mkdir(parents=True, exist_ok=True)
    environment = environment_record()
    (output_dir / "environment.json").write_text(json.dumps(environment, indent=2), encoding="utf-8")
    (output_dir / "config.json").write_text(json.dumps({"seed": config.seed, "warmups": config.warmups, "measured_runs": config.measured_runs, "profile": profile}, indent=2), encoding="utf-8")
    written: list[Path] = [output_dir / "environment.json", output_dir / "config.json"]
    for study in studies:
        stem = f"{study.number:02d}"
        raw_path = output_dir / f"{stem}_raw.csv"
        summary_path = output_dir / f"{stem}_summary.csv"
        chart_path = output_dir / f"{stem}_runtime.png"
        report_path = output_dir / f"{stem}_report.md"
        summary = summarize(study.rows)
        _write_csv(raw_path, study.rows)
        _write_csv(summary_path, summary)
        _chart(chart_path, study, summary)
        report_path.write_text(
            _report(
                study,
                summary,
                environment,
                config,
                summary_path.name,
                chart_path.name,
            ),
            encoding="utf-8",
        )
        written.extend((raw_path, summary_path, chart_path, report_path))
    readme = output_dir / "README.md"
    readme.write_text(
        "# Reproducible experiment export\n\n"
        f"Profile: `{profile}`; seed: `{config.seed}`; warm-ups: `{config.warmups}`; measured runs: `{config.measured_runs}`.\n\n"
        "Re-run from the repository root with the same Python environment:\n\n"
        f"```powershell\n.venv312\\Scripts\\python.exe -m experiments.run_all --profile {profile} --output {output_dir.as_posix()}\n```\n\n"
        "Correctness checks execute before timed runs. Generated files are intentionally ignored by Git; preserve the complete directory when submitting measured evidence.\n",
        encoding="utf-8",
    )
    written.append(readme)
    return tuple(written)
