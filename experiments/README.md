# Experiment runner

Run all five required studies from the repository root:

```powershell
.venv312\Scripts\python.exe -m experiments.run_all --profile standard --output experiments/results/latest
```

The standard profile uses one untimed warm-up and five measured runs for every
case. `--runs` rejects values below five and `--warmups` rejects zero. The
smaller `quick` profile keeps the same repetition policy for CI/smoke checks.
All random inputs derive from `--seed` (default `20261120`).

The timed callable contains the algorithm operation only. Setup, correctness
checks, CSV/JSON writing, chart generation, rendering, sleeps, and assertions
are outside timing. Event insertion intentionally includes constructing and
filling a fresh queue; event extraction pre-fills the queue outside timing.

Each export contains raw CSV rows, metric-aware mean/median/sample-standard-
deviation summaries, PNG charts rendered by Matplotlib's non-interactive Agg
backend, per-study dataset/result tables and measured interpretations, the
exact configuration, and the detected environment. The frozen `results/latest`
export is tracked for delivery; other result directories remain ignored.
`perf_counter_ns()` returns timestamps in nanosecond units but does not promise
nanosecond clock resolution; the actual clock metadata is exported.
