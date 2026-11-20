# Experiment 1 — BFS and DFS

## Objective

Compare traversal work and runtime as V and E grow in sparse and denser connected graphs.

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

All pseudo-random inputs use fixed root seed `20261120`. Input sizes: `50, 100, 200, 400`. Cases: `denser, sparse`. Production graph, cost, selection, event, sorting, top-k, and comparator implementations are called directly.

## Procedure

Generate one fixed directed instance per size/density; verify BFS with an independent queue oracle and DFS reachability/components, then warm up once and time each traversal five times. Each case uses 1 untimed warm-up(s) and 5 measured runs. Rendering, file I/O, sleeps, charting, summaries, and correctness assertions are outside timed regions. Setup is outside timing except where the operation is explicitly insertion/construction.

## Metrics and results

Runtime, V, E, visited vertices, and examined edges.

- Raw measurements: `01_raw.csv`
- Summary (mean, median, sample standard deviation, min, max): `01_summary.csv`
- Offline chart: `01_runtime.png`

![Mean runtime chart](01_runtime.png)

### Result table

| algorithm | case | input size | vertices | edges | mean ms | visited vertices | examined edges |
|---|---|---|---|---|---|---|---|
| BFS | denser | 50 | 50 | 400 | 0.2330 | 50 | 400 |
| BFS | denser | 100 | 100 | 800 | 0.5116 | 100 | 800 |
| BFS | denser | 200 | 200 | 1600 | 0.9681 | 200 | 1600 |
| BFS | denser | 400 | 400 | 3200 | 1.9859 | 400 | 3200 |
| BFS | sparse | 50 | 50 | 100 | 0.1481 | 50 | 100 |
| BFS | sparse | 100 | 100 | 200 | 0.6231 | 100 | 200 |
| BFS | sparse | 200 | 200 | 400 | 0.7676 | 200 | 400 |
| BFS | sparse | 400 | 400 | 800 | 1.1444 | 400 | 800 |
| DFS | denser | 50 | 50 | 400 | 1.9858 | 50 | 1158 |
| DFS | denser | 100 | 100 | 800 | 6.4476 | 100 | 2358 |
| DFS | denser | 200 | 200 | 1600 | 15.0984 | 200 | 4737 |
| DFS | denser | 400 | 400 | 3200 | 72.3593 | 400 | 9541 |
| DFS | sparse | 50 | 50 | 100 | 0.9612 | 50 | 300 |
| DFS | sparse | 100 | 100 | 200 | 3.7775 | 100 | 605 |
| DFS | sparse | 200 | 200 | 400 | 15.7571 | 200 | 1210 |
| DFS | sparse | 400 | 400 | 800 | 40.0537 | 400 | 2416 |

## Interpretation

BFS/sparse: size 50→400, examined-edge count 100→800 (8.00×), mean runtime 7.73×; BFS/denser: size 50→400, examined-edge count 400→3200 (8.00×), mean runtime 8.52×; DFS/sparse: size 50→400, examined-edge count 300→2416 (8.05×), mean runtime 41.67×; DFS/denser: size 50→400, examined-edge count 1158→9541 (8.24×), mean runtime 36.44×. The counters grow linearly with the generated V+E; timing ratios are observations, not a complexity proof.

Interpret runtime alongside examined edges; both traversals have O(V+E) traversal complexity. DFS cycle/component analysis adds further linear passes.

## Theoretical complexity

Complexity claims come from the algorithm definitions, not from fitting these timing samples. See the interpretation and project architecture/requirements documents for the relevant bounds.

## Limitations

Synthetic graphs are connected and use edge factors 2 and 8; timings do not establish asymptotic complexity and include result allocation. Results describe this recorded environment and workload, not every machine or input distribution.

## Conclusion

Correctness is checked separately; raw counters allow measured growth to be compared with O(V+E).
