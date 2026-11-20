"""Shared timing and summary utilities.

``perf_counter_ns`` returns integer nanosecond timestamps, but its underlying
clock resolution is platform-dependent and is recorded with every export.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from statistics import mean, median, stdev
from time import perf_counter_ns
from typing import Generic, TypeVar


StateT = TypeVar("StateT")
ResultT = TypeVar("ResultT")


@dataclass(frozen=True, slots=True)
class BenchmarkConfig:
    warmups: int = 1
    measured_runs: int = 5
    seed: int = 20261120

    def __post_init__(self) -> None:
        if self.warmups < 1:
            raise ValueError("at least one warm-up is required")
        if self.measured_runs < 5:
            raise ValueError("at least five measured runs are required")


@dataclass(frozen=True, slots=True)
class TimedRun(Generic[ResultT]):
    run: int
    runtime_ns: int
    result: ResultT


def benchmark(
    operation: Callable[[StateT], ResultT],
    config: BenchmarkConfig,
    *,
    setup: Callable[[], StateT],
) -> tuple[TimedRun[ResultT], ...]:
    """Time only ``operation``; invoke setup and discard warm-ups outside it."""
    for _ in range(config.warmups):
        operation(setup())
    samples: list[TimedRun[ResultT]] = []
    for run in range(1, config.measured_runs + 1):
        state = setup()
        started = perf_counter_ns()
        result = operation(state)
        elapsed = perf_counter_ns() - started
        samples.append(TimedRun(run, elapsed, result))
    return tuple(samples)


def runtime_summary(values: list[int]) -> dict[str, float | int]:
    if not values:
        raise ValueError("cannot summarize an empty sample")
    return {
        "runs": len(values),
        "mean_ns": mean(values),
        "median_ns": median(values),
        "stdev_ns": stdev(values) if len(values) > 1 else 0.0,
        "min_ns": min(values),
        "max_ns": max(values),
    }
