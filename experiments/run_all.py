"""Command-line entry point for all five reproducible studies."""

from __future__ import annotations

import argparse
from pathlib import Path

from experiments.harness import BenchmarkConfig
from experiments.output import export_results
from experiments.studies import run_all


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description=__doc__)
    result.add_argument("--profile", choices=("standard", "quick"), default="standard")
    result.add_argument("--output", type=Path, default=Path("experiments/results/latest"))
    result.add_argument("--seed", type=int, default=20261120)
    result.add_argument("--warmups", type=int, default=1)
    result.add_argument("--runs", type=int, default=5)
    return result


def main() -> int:
    args = parser().parse_args()
    config = BenchmarkConfig(args.warmups, args.runs, args.seed)
    studies = run_all(config, args.profile)
    paths = export_results(studies, args.output, config, args.profile)
    raw_rows = sum(len(study.rows) for study in studies)
    print(f"completed 5 studies; {raw_rows} raw measured rows; {len(paths)} files in {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
