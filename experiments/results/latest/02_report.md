# Experiment 2 — Dijkstra and A*

## Objective

Compare two optimal weighted searches across generated sizes, shipped circuits, and route-cost presets.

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

All pseudo-random inputs use fixed root seed `20261120`. Input sizes: `20, 50, 100, 200`. Cases: `Desert Switchbacks, Forest Ring, Harbor Loop, synthetic-100, synthetic-200, synthetic-50`. Presets: `balanced, economy, safety, speed`. Production graph, cost, selection, event, sorting, top-k, and comparator implementations are called directly.

## Procedure

Reuse identical graph/model instances, verify equal costs before timing, warm up once, then time each search. Synthetic vertex i is at (i, 17i mod 23); distance is endpoint Euclidean distance plus a seeded value in [1,6), base time is distance divided by a seeded speed in [6,10), fuel is 0.5+distance/25, difficulty is 1..5, and obstacle penalty is 0..3. Shipped-circuit coordinates/costs come unchanged from their authoritative templates. The four CostPreset weight vectors and shared references are those recorded in DEC-001/DEC-002. Each case uses 1 untimed warm-up(s) and 5 measured runs. Rendering, file I/O, sleeps, charting, summaries, and correctness assertions are outside timed regions. Setup is outside timing except where the operation is explicitly insertion/construction.

## Metrics and results

Runtime, expanded vertices, relaxed edges, heap operations, and final normalized scalar cost.

- Raw measurements: `02_raw.csv`
- Summary (mean, median, sample standard deviation, min, max): `02_summary.csv`
- Offline chart: `02_runtime.png`

![Mean runtime chart](02_runtime.png)

### Result table

| algorithm | case | preset | input size | mean ms | expanded vertices | relaxed edges | heap operations | optimal cost |
|---|---|---|---|---|---|---|---|---|
| A* | Desert Switchbacks | balanced | 20 | 0.2701 | 2 | 2 | 5 | 0.130124 |
| A* | Desert Switchbacks | economy | 20 | 0.8892 | 2 | 2 | 5 | 0.0887745 |
| A* | Desert Switchbacks | safety | 20 | 0.3187 | 2 | 2 | 5 | 0.20277 |
| A* | Desert Switchbacks | speed | 20 | 0.3399 | 2 | 2 | 5 | 0.126141 |
| A* | Forest Ring | balanced | 20 | 0.2950 | 2 | 2 | 5 | 0.143578 |
| A* | Forest Ring | economy | 20 | 0.2742 | 2 | 2 | 5 | 0.0998216 |
| A* | Forest Ring | safety | 20 | 0.2701 | 2 | 2 | 5 | 0.278198 |
| A* | Forest Ring | speed | 20 | 0.2661 | 2 | 2 | 5 | 0.116854 |
| A* | Harbor Loop | balanced | 20 | 0.2528 | 2 | 2 | 5 | 0.0974375 |
| A* | Harbor Loop | economy | 20 | 0.2502 | 2 | 2 | 5 | 0.0661875 |
| A* | Harbor Loop | safety | 20 | 0.2574 | 2 | 2 | 5 | 0.117688 |
| A* | Harbor Loop | speed | 20 | 0.2760 | 2 | 2 | 5 | 0.108188 |
| A* | synthetic-100 | balanced | 100 | 27.1867 | 26 | 90 | 117 | 0.40711 |
| A* | synthetic-100 | economy | 100 | 25.2934 | 24 | 84 | 109 | 0.298233 |
| A* | synthetic-100 | safety | 100 | 23.5122 | 30 | 105 | 136 | 0.728191 |
| A* | synthetic-100 | speed | 100 | 25.6793 | 26 | 94 | 121 | 0.335686 |
| A* | synthetic-200 | balanced | 200 | 110.7335 | 195 | 282 | 543 | 0.71269 |
| A* | synthetic-200 | economy | 200 | 104.9787 | 199 | 284 | 551 | 0.54535 |
| A* | synthetic-200 | safety | 200 | 109.3691 | 139 | 268 | 439 | 0.953242 |
| A* | synthetic-200 | speed | 200 | 115.9517 | 199 | 286 | 548 | 0.589977 |
| A* | synthetic-50 | balanced | 50 | 7.2280 | 20 | 53 | 74 | 0.202204 |
| A* | synthetic-50 | economy | 50 | 7.7069 | 19 | 51 | 71 | 0.152065 |
| A* | synthetic-50 | safety | 50 | 12.4235 | 29 | 64 | 94 | 0.352804 |
| A* | synthetic-50 | speed | 50 | 7.8043 | 18 | 51 | 70 | 0.163733 |
| Dijkstra | Desert Switchbacks | balanced | 20 | 0.0965 | 3 | 5 | 9 | 0.130124 |
| Dijkstra | Desert Switchbacks | economy | 20 | 0.0780 | 3 | 5 | 9 | 0.0887745 |
| Dijkstra | Desert Switchbacks | safety | 20 | 0.0946 | 3 | 5 | 9 | 0.20277 |
| Dijkstra | Desert Switchbacks | speed | 20 | 0.0781 | 3 | 5 | 9 | 0.126141 |
| Dijkstra | Forest Ring | balanced | 20 | 0.1218 | 4 | 6 | 11 | 0.143578 |
| Dijkstra | Forest Ring | economy | 20 | 0.0807 | 3 | 5 | 9 | 0.0998216 |
| Dijkstra | Forest Ring | safety | 20 | 0.1210 | 4 | 6 | 11 | 0.278198 |
| Dijkstra | Forest Ring | speed | 20 | 0.1019 | 4 | 6 | 11 | 0.116854 |
| Dijkstra | Harbor Loop | balanced | 20 | 0.0798 | 3 | 5 | 9 | 0.0974375 |
| Dijkstra | Harbor Loop | economy | 20 | 0.0842 | 3 | 5 | 9 | 0.0661875 |
| Dijkstra | Harbor Loop | safety | 20 | 0.0781 | 3 | 5 | 9 | 0.117688 |
| Dijkstra | Harbor Loop | speed | 20 | 0.1308 | 4 | 8 | 13 | 0.108188 |
| Dijkstra | synthetic-100 | balanced | 100 | 2.0414 | 31 | 99 | 135 | 0.40711 |
| Dijkstra | synthetic-100 | economy | 100 | 1.9871 | 31 | 98 | 133 | 0.298233 |
| Dijkstra | synthetic-100 | safety | 100 | 2.3596 | 30 | 103 | 135 | 0.728191 |
| Dijkstra | synthetic-100 | speed | 100 | 2.4427 | 39 | 107 | 151 | 0.335686 |
| Dijkstra | synthetic-200 | balanced | 200 | 12.1737 | 200 | 273 | 544 | 0.71269 |
| Dijkstra | synthetic-200 | economy | 200 | 10.9390 | 200 | 267 | 533 | 0.54535 |
| Dijkstra | synthetic-200 | safety | 200 | 10.8226 | 151 | 262 | 445 | 0.953242 |
| Dijkstra | synthetic-200 | speed | 200 | 11.6890 | 200 | 272 | 543 | 0.589977 |
| Dijkstra | synthetic-50 | balanced | 50 | 1.4808 | 26 | 59 | 86 | 0.202204 |
| Dijkstra | synthetic-50 | economy | 50 | 1.7611 | 27 | 58 | 86 | 0.152065 |
| Dijkstra | synthetic-50 | safety | 50 | 1.3616 | 32 | 66 | 100 | 0.352804 |
| Dijkstra | synthetic-50 | speed | 50 | 1.2837 | 26 | 62 | 90 | 0.163733 |

## Interpretation

Across 24 graph/preset conditions, A* expanded fewer vertices in 23, equal in 1, and more in 0; non-fewer cases: synthetic-100/safety equal at 30. Every paired optimal cost matched.

A* expanded fewer vertices in 115 measured run rows; equal or greater expansion is retained rather than filtered. Both algorithms use the same cost model.

## Theoretical complexity

Complexity claims come from the algorithm definitions, not from fitting these timing samples. See the interpretation and project architecture/requirements documents for the relevant bounds.

## Limitations

Circuit start-to-finish legs are small; the admissible heuristic may fall back toward zero, and Python runtime noise can dominate small instances. Results describe this recorded environment and workload, not every machine or input distribution.

## Conclusion

All compared costs matched under the documented consistent heuristic conditions.
