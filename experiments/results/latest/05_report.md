# Experiment 5 — Sorting and top-k

## Objective

Compare all three manual championship sorts and size-k heap retrieval on four input orders.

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

All pseudo-random inputs use fixed root seed `20261120`. Input sizes: `100, 500, 1000, 2500`. Cases: `duplicate-heavy, random, reverse, sorted`. Top-k values: `5, 90, 450, 900, 2250`. Production graph, cost, selection, event, sorting, top-k, and comparator implementations are called directly.

## Procedure

Generate fixed total-comparator records, derive sorted/reverse/duplicate-heavy forms outside timing, verify all full rankings against Merge Sort and top-k against its prefix, then measure identical inputs. Each case uses 1 untimed warm-up(s) and 5 measured runs. Rendering, file I/O, sleeps, charting, summaries, and correctness assertions are outside timed regions. Setup is outside timing except where the operation is explicitly insertion/construction.

## Metrics and results

Runtime and comparator counts by n, input pattern, algorithm, and k (5 or about 0.9n).

- Raw measurements: `05_raw.csv`
- Summary (mean, median, sample standard deviation, min, max): `05_summary.csv`
- Offline chart: `05_runtime.png`

![Mean runtime chart](05_runtime.png)

### Result table

| algorithm | case | input size | k | mean ms | comparisons |
|---|---|---|---|---|---|
| Heap Sort | duplicate-heavy | 100 |  | 1.4541 | 1045 |
| Heap Sort | duplicate-heavy | 500 |  | 8.2380 | 7492 |
| Heap Sort | duplicate-heavy | 1000 |  | 24.5762 | 17000 |
| Heap Sort | duplicate-heavy | 2500 |  | 64.1559 | 49346 |
| Heap Sort | random | 100 |  | 1.4329 | 1025 |
| Heap Sort | random | 500 |  | 7.0876 | 7380 |
| Heap Sort | random | 1000 |  | 83.9712 | 16828 |
| Heap Sort | random | 2500 |  | 48.6168 | 48852 |
| Heap Sort | reverse | 100 |  | 0.9124 | 944 |
| Heap Sort | reverse | 500 |  | 7.2978 | 7010 |
| Heap Sort | reverse | 1000 |  | 18.5181 | 15965 |
| Heap Sort | reverse | 2500 |  | 79.2097 | 46694 |
| Heap Sort | sorted | 100 |  | 1.3447 | 1081 |
| Heap Sort | sorted | 500 |  | 8.8887 | 7756 |
| Heap Sort | sorted | 1000 |  | 20.8065 | 17583 |
| Heap Sort | sorted | 2500 |  | 51.0168 | 51032 |
| Merge Sort | duplicate-heavy | 100 |  | 1.0287 | 525 |
| Merge Sort | duplicate-heavy | 500 |  | 5.0621 | 3610 |
| Merge Sort | duplicate-heavy | 1000 |  | 13.3612 | 8095 |
| Merge Sort | duplicate-heavy | 2500 |  | 36.8809 | 23098 |
| Merge Sort | random | 100 |  | 1.0532 | 542 |
| Merge Sort | random | 500 |  | 6.0055 | 3856 |
| Merge Sort | random | 1000 |  | 10.7918 | 8698 |
| Merge Sort | random | 2500 |  | 29.8004 | 25111 |
| Merge Sort | reverse | 100 |  | 0.4168 | 356 |
| Merge Sort | reverse | 500 |  | 4.4590 | 2272 |
| Merge Sort | reverse | 1000 |  | 10.3890 | 5044 |
| Merge Sort | reverse | 2500 |  | 23.7916 | 14752 |
| Merge Sort | sorted | 100 |  | 0.3912 | 316 |
| Merge Sort | sorted | 500 |  | 2.6456 | 2216 |
| Merge Sort | sorted | 1000 |  | 6.6624 | 4932 |
| Merge Sort | sorted | 2500 |  | 25.5093 | 13652 |
| Quick Sort | duplicate-heavy | 100 |  | 1.1183 | 726 |
| Quick Sort | duplicate-heavy | 500 |  | 6.8529 | 4938 |
| Quick Sort | duplicate-heavy | 1000 |  | 17.6685 | 11381 |
| Quick Sort | duplicate-heavy | 2500 |  | 53.5712 | 32012 |
| Quick Sort | random | 100 |  | 0.9297 | 788 |
| Quick Sort | random | 500 |  | 5.6036 | 5426 |
| Quick Sort | random | 1000 |  | 12.4883 | 11901 |
| Quick Sort | random | 2500 |  | 87.3561 | 32264 |
| Quick Sort | reverse | 100 |  | 1.0556 | 791 |
| Quick Sort | reverse | 500 |  | 6.3189 | 6711 |
| Quick Sort | reverse | 1000 |  | 19.9931 | 17292 |
| Quick Sort | reverse | 2500 |  | 68.4643 | 61796 |
| Quick Sort | sorted | 100 |  | 1.9761 | 880 |
| Quick Sort | sorted | 500 |  | 8.2977 | 8157 |
| Quick Sort | sorted | 1000 |  | 27.9861 | 21627 |
| Quick Sort | sorted | 2500 |  | 89.6136 | 79751 |
| Top-k heap | duplicate-heavy | 100 | 5 | 1.7994 | 393 |
| Top-k heap | duplicate-heavy | 100 | 90 | 1.5270 | 1090 |
| Top-k heap | duplicate-heavy | 500 | 5 | 3.1971 | 1993 |
| Top-k heap | duplicate-heavy | 500 | 450 | 13.8156 | 7960 |
| Top-k heap | duplicate-heavy | 1000 | 5 | 9.2090 | 3993 |
| Top-k heap | duplicate-heavy | 1000 | 900 | 30.7127 | 18163 |
| Top-k heap | duplicate-heavy | 2500 | 5 | 19.2992 | 9993 |
| Top-k heap | duplicate-heavy | 2500 | 2250 | 85.9722 | 52981 |
| Top-k heap | random | 100 | 5 | 0.5979 | 396 |
| Top-k heap | random | 100 | 90 | 1.2573 | 1044 |
| Top-k heap | random | 500 | 5 | 4.0701 | 1991 |
| Top-k heap | random | 500 | 450 | 11.1826 | 7543 |
| Top-k heap | random | 1000 | 5 | 8.3106 | 4000 |
| Top-k heap | random | 1000 | 900 | 26.8241 | 17158 |
| Top-k heap | random | 2500 | 5 | 18.9687 | 9998 |
| Top-k heap | random | 2500 | 2250 | 140.5117 | 49478 |
| Top-k heap | reverse | 100 | 5 | 0.6224 | 437 |
| Top-k heap | reverse | 100 | 90 | 1.1091 | 944 |
| Top-k heap | reverse | 500 | 5 | 3.0215 | 2237 |
| Top-k heap | reverse | 500 | 450 | 9.2995 | 7002 |
| Top-k heap | reverse | 1000 | 5 | 7.0761 | 4487 |
| Top-k heap | reverse | 1000 | 900 | 25.2049 | 15957 |
| Top-k heap | reverse | 2500 | 5 | 17.6458 | 11237 |
| Top-k heap | reverse | 2500 | 2250 | 77.1825 | 46670 |
| Top-k heap | sorted | 100 | 5 | 0.7918 | 392 |
| Top-k heap | sorted | 100 | 90 | 2.1309 | 1296 |
| Top-k heap | sorted | 500 | 5 | 3.5414 | 1992 |
| Top-k heap | sorted | 500 | 450 | 15.9072 | 9770 |
| Top-k heap | sorted | 1000 | 5 | 7.5259 | 3992 |
| Top-k heap | sorted | 1000 | 900 | 35.8901 | 22512 |
| Top-k heap | sorted | 2500 | 5 | 19.5309 | 9992 |
| Top-k heap | sorted | 2500 | 2250 | 96.5617 | 66627 |

## Interpretation

Top-k had lower observed mean runtime than Merge Sort in 11/16 small-k conditions and 0/16 near-n conditions. This machine/workload observation is reported separately from O(n log k) and sorting complexity.

Merge/Heap have O(n log n) worst-case time; Quick Sort is average O(n log n), worst O(n^2); top-k is O(n log k), so its advantage depends on k.

## Theoretical complexity

Complexity claims come from the algorithm definitions, not from fitting these timing samples. See the interpretation and project architecture/requirements documents for the relevant bounds.

## Limitations

Python allocation and function-call costs are included; generated standings are synthetic, and a total ID tie-break means records are not comparator-equal even in duplicate-heavy data. Results describe this recorded environment and workload, not every machine or input distribution.

## Conclusion

Every sort and top-k result agreed with the common championship comparator ranking.
