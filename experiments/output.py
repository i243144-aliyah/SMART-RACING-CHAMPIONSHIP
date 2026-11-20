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
from typing import Any

from experiments.harness import BenchmarkConfig, runtime_summary
from experiments.studies import Row, Study


GROUP_FIELDS = ("algorithm", "case", "input_size", "preset", "k")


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
    grouped: dict[tuple[Any, ...], list[int]] = defaultdict(list)
    for row in rows:
        key = tuple(row.get(field, "") for field in GROUP_FIELDS)
        grouped[key].append(int(row["runtime_ns"]))
    summaries: list[Row] = []
    for key, runtimes in grouped.items():
        row = {field: value for field, value in zip(GROUP_FIELDS, key)}
        row.update(runtime_summary(runtimes))
        summaries.append(row)
    summaries.sort(key=lambda row: tuple(str(row.get(field, "")) for field in GROUP_FIELDS))
    return tuple(summaries)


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


def _report(study: Study, environment: dict[str, Any], config: BenchmarkConfig, summary_name: str, chart_name: str) -> str:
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

All pseudo-random inputs use fixed root seed `{config.seed}`. Exact cases and sizes are in the raw CSV. Production graph, cost, selection, event, sorting, top-k, and comparator implementations are called directly.

## Procedure

{study.procedure} Each case uses {config.warmups} untimed warm-up(s) and {config.measured_runs} measured runs. Rendering, file I/O, sleeps, charting, summaries, and correctness assertions are outside timed regions. Setup is outside timing except where the operation is explicitly insertion/construction.

## Metrics and results

{study.metrics}

- Raw measurements: `{study.number:02d}_raw.csv`
- Summary (mean, median, sample standard deviation, min, max): `{summary_name}`
- Offline chart: `{chart_name}`

![Mean runtime chart]({chart_name})

## Interpretation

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
        report_path.write_text(_report(study, environment, config, summary_path.name, chart_path.name), encoding="utf-8")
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
