# Experiment 4 — Event priority queue

## Objective

Measure custom-heap insertion/extraction and validate deterministic event ordering and lifecycle behavior.

## Hardware/software environment

- Platform: `Windows-11-10.0.22000-SP0`
- Machine: `AMD64`
- Processor string: `Intel64 Family 6 Model 58 Stepping 9, GenuineIntel`
- Python: `3.12.10 (tags/v3.12.10:0cc8128, Apr  8 2025, 12:21:36) [MSC v.1943 64 bit (AMD64)]`
- Interpreter mode: debug `False`, optimization level `0`
- Timer: `QueryPerformanceCounter()`, reported resolution `1e-07` seconds
- Packages: `{'pygame-ce': '2.5.8', 'pytest': '9.2.0', 'matplotlib': '3.11.2'}`

`perf_counter_ns()` supplies integer timestamps in nanoseconds; this does not imply nanosecond measurement resolution.

## Input generation and dataset sizes

All pseudo-random inputs use fixed root seed `20261120`. Input sizes: `100, 500, 1000, 5000`. Cases: `cancelled-extraction, extraction, insertion`. Production graph, cost, selection, event, sorting, top-k, and comparator implementations are called directly.

## Procedure

Create fixed equal-time/priority-rich event sets. Insertion includes constructing and filling a new queue; extraction setup pre-fills outside timing. Verify key order, lazy cancellation, and an explicit EventEngine expiration before timing. Each case uses 1 untimed warm-up(s) and 5 measured runs. Rendering, file I/O, sleeps, charting, summaries, and correctness assertions are outside timed regions. Setup is outside timing except where the operation is explicitly insertion/construction.

## Metrics and results

Insertion/extraction runtime, scheduled count, live extractions, and logical heap operations.

- Raw measurements: `04_raw.csv`
- Summary (mean, median, sample standard deviation, min, max): `04_summary.csv`
- Offline chart: `04_runtime.png`

![Mean runtime chart](04_runtime.png)

### Result table

| case | input size | mean ms | heap operations | live extractions |
|---|---|---|---|---|
| cancelled-extraction | 100 | 0.8402 | 100 | 90 |
| cancelled-extraction | 500 | 6.8676 | 500 | 450 |
| cancelled-extraction | 1000 | 16.4221 | 1000 | 900 |
| cancelled-extraction | 5000 | 111.6475 | 5000 | 4500 |
| extraction | 100 | 0.6828 | 100 | 100 |
| extraction | 500 | 5.4154 | 500 | 500 |
| extraction | 1000 | 16.1254 | 1000 | 1000 |
| extraction | 5000 | 108.4389 | 5000 | 5000 |
| insertion | 100 | 0.3642 | 100 | 100 |
| insertion | 500 | 2.5954 | 500 | 500 |
| insertion | 1000 | 5.6750 | 1000 | 1000 |
| insertion | 5000 | 38.4455 | 5000 | 5000 |

## Interpretation

Insertion grew from 0.364 ms at n=100 to 38.446 ms at n=5000 (105.55× observed). Exact key ordering, lazy cancellation, and expiration checks passed separately.

EventQueue insert/extract use custom O(log n) heap operations; a full fill or drain is O(n log n). Historical event IDs and insertion sequences use O(1) set membership, while cancelled entries are discarded lazily during extraction.

## Theoretical complexity

Complexity claims come from the algorithm definitions, not from fitting these timing samples. See the interpretation and project architecture/requirements documents for the relevant bounds.

## Limitations

Logical queue operations are reported, not internal comparison/swap counters. Object allocation and validation are included in insertion; queue prefill is excluded from extraction. Results describe this recorded environment and workload, not every machine or input distribution.

## Conclusion

Timestamp/priority/sequence ordering, cancellation, and expiration checks passed before measurements.
