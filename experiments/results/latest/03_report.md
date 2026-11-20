# Experiment 3 — Dynamic programming and Greedy

## Objective

Measure exact 0/1 Knapsack against deterministic ratio-greedy over varying item counts and budgets.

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

All pseudo-random inputs use fixed root seed `20261120`. Input sizes: `3, 8, 16, 32, 64`. Cases: `counterexample-2, counterexample-3, generated-16, generated-32, generated-64, generated-8, supplied`. Production graph, cost, selection, event, sorting, top-k, and comparator implementations are called directly.

## Procedure

Use the supplied 30-versus-48 case, two additional strict counterexamples, and seeded instances. Verify DP exhaustively for every instance with at most 16 items before timing. Each case uses 1 untimed warm-up(s) and 5 measured runs. Rendering, file I/O, sleeps, charting, summaries, and correctness assertions are outside timed regions. Setup is outside timing except where the operation is explicitly insertion/construction.

## Metrics and results

Runtime, selected IDs, total cost/benefit, and DP state count.

- Raw measurements: `03_raw.csv`
- Summary (mean, median, sample standard deviation, min, max): `03_summary.csv`
- Offline chart: `03_runtime.png`

![Mean runtime chart](03_runtime.png)

### Result table

| algorithm | case | input size | budget | mean ms | selected items | total benefit | dp states |
|---|---|---|---|---|---|---|---|
| DP | counterexample-2 | 3 | 6 | 0.0137 | 2|3 | 28 | 28 |
| DP | counterexample-3 | 3 | 8 | 0.0176 | 2|3 | 46 | 36 |
| DP | generated-16 | 16 | 32 | 0.1475 | 2|4|5|7|8|10|13|14|15 | 256 | 561 |
| DP | generated-32 | 32 | 64 | 0.5965 | 0|3|5|6|7|8|9|10|11|13|14|17|20|21|23|26|27|28|30 | 476 | 2145 |
| DP | generated-64 | 64 | 128 | 3.7402 | 1|2|3|5|6|7|9|10|11|12|13|14|15|18|19|21|22|23|24|27|28|29|30|33|40|45|46|48|49|53|56|58|59|60|61|63 | 961 | 8385 |
| DP | generated-8 | 8 | 16 | 0.0454 | 3|5|6|7 | 106 | 153 |
| DP | supplied | 3 | 10 | 0.0162 | 2|3 | 48 | 44 |
| Greedy | counterexample-2 | 3 | 6 | 0.0124 | 1 | 20 |  |
| Greedy | counterexample-3 | 3 | 8 | 0.0094 | 1 | 30 |  |
| Greedy | generated-16 | 16 | 32 | 0.0587 | 7|13|2|5|4|10|14|15|1 | 252 |  |
| Greedy | generated-32 | 32 | 64 | 0.1836 | 3|10|14|28|9|20|23|11|27|7|30|13|5|21|26|8|0|17|6 | 476 |  |
| Greedy | generated-64 | 64 | 128 | 1.7045 | 15|24|29|58|63|13|22|28|60|18|14|40|53|5|56|48|9|1|23|6|49|2|59|61|3|7|45|10|30|11|12|46|21|19|33|16|4|32 | 956 |  |
| Greedy | generated-8 | 8 | 16 | 0.0176 | 6|7|5|3 | 106 |  |
| Greedy | supplied | 3 | 10 | 0.0108 | 1 | 30 |  |

## Interpretation

supplied: Greedy 30 vs DP 48; counterexample-2: Greedy 20 vs DP 28; counterexample-3: Greedy 30 vs DP 46. DP state counts follow (items+1)(budget+1), and exhaustive checks matched DP for all cases through 16 items.

All 3 designated cases show greedy strictly below DP. DP states equal (items+1)(budget+1), while greedy is a heuristic.

## Theoretical complexity

Complexity claims come from the algorithm definitions, not from fitting these timing samples. See the interpretation and project architecture/requirements documents for the relevant bounds.

## Limitations

The budget is the documented scalar pickup-planning budget, not fuel, time, and nitro combined; exhaustive verification is deliberately limited by 2^n growth. Results describe this recorded environment and workload, not every machine or input distribution.

## Conclusion

DP matched exhaustive search on all small cases and greedy remained feasible and deterministic.
