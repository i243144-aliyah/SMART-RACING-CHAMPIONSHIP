# Smart Racing Championship — Final Implementation Audit Report

Audit date: 21 November 2026  
Audit basis: all 14 pages of `Project.pdf`, the complete
`PROJECT_REQUIREMENTS.md`, implementation source, traceability documents,
generated experiment artifacts, automated tests, and the packaged executable.

> This is an implementation/audit report. It is not a substitute for the
> mandatory Section 9.2 technical report PDF, which still needs team identity,
> full academic presentation, review, and PDF export.

## Final verdict

The **game implementation is complete under automated evidence** for the
mandatory graph, algorithm, simulation, event, resource, championship,
visualization, experiment, and executable requirements. No mandatory code
behavior is currently known to fail.

The **overall project submission is not complete**. The technical report PDF
and correctly named final ZIP are absent. Real-display GUI play-testing,
cross-machine executable testing, team identity/contribution details, demo/viva
attendance, and Google Classroom submission require human or external evidence.

Section 8's three advanced challenges are bonus and are not counted as missing
mandatory work. The mandatory MST and backtracking families are implemented
and integrated independently of bonus selection.

## Audit evidence

| Check | Result |
|---|---|
| Original specification | All 14 pages of `Project.pdf` read; no substantive requirement conflict with the Markdown transcription found |
| Full automated suite | 134/134 passed in 14.78 seconds using isolated audit temp/cache paths; no warnings |
| Deterministic final regressions | Three circuits, preset divergence, A*/Dijkstra agreement, five screens, 12 shared implementations, and repeated three-race championships pass |
| Compilation | `compileall` completed without diagnostics |
| Dependency health | `pip check`: no broken requirements |
| Packaged application | `dist/SmartRacingChampionship.exe --headless-smoke` exited 0 |
| Executable SHA-256 | `22E225C9D8946603BD4882EE018394ED4272C011D07F192153A6267D77898536` |
| Experiment export | 850 raw rows, zero incorrect rows, 23 tracked output artifacts |
| Manual GUI evidence | 5 automated checklist items recorded; 29 real-display/manual items remain unchecked |

Verified environment: Python 3.12.10, pygame-ce 2.5.8, pytest 9.2.0,
Matplotlib 3.11.2, and PyInstaller 6.22.3.

## Mandatory implementation summary

| Requirement area | Status | Implementation/evidence summary |
|---|---|---|
| Graph/data model | PASS | Validated adjacency-list `Vertex`, `Edge`, `TrackGraph`, racer, event, circuit, result, and standing records; directed/undirected, blocked/restricted, services, sparse/disconnected/cyclic/dead-end cases covered |
| Route costs | PASS | One normalized non-negative scalar model with Balanced, Speed, Economy, and Safety presets; displayed and optimized cost is shared |
| Circuit content | PASS | Three validator-approved circuits; each has 20 vertices, 10 ordered checkpoints, two shortcuts, two fuel stations, two nitro pickups, a dead end, difficulty levels 1–5, alternatives/cycles, and directed roads |
| Race simulation | PASS | Fixed-step, rendering-independent engine; four racers; two/three laps; ordered checkpoints; legal edge motion; fuel, refuel, nitro, finish, DNF, commands, closures, and deterministic recovery |
| Opponents | PASS | Fixed-main, shortcut-first/fallback, and minimum-distance/recompute strategies with documented below-25% refuelling behavior |
| Dynamic events | PASS | Custom min-heap ordered by `(triggerTime, priority, insertionSequence)`; six event types/priorities; lazy cancellation; deterministic expiry; independent overlap; validation; rerouting |
| Championship | PASS | Full 25/18/15/12/10/8/6/4/2/1 table; zero unfinished points policy; one total comparator; three-race aggregation and champion |
| GUI | PASS under automation; manual gate open | Five Pygame screens, keyboard/mouse navigation, vector rendering, shared fixed-step engine, commands, Lab playback, and dashboard are automated; subjective real-display usability is not yet verified |
| Tests | PASS | 134 tests cover Section 9.1 graph, routing, resources, events, sorting, race, DNF, closure, multi-lap, and standings cases |
| Experiments | PASS | Five reproducible studies with fixed seeds, warm-up, five measured runs, raw CSV, summaries, charts, environment metadata, interpretation, limitations, and conclusions |
| Executable/source/README | PASS locally | Source and Windows executable present; README includes setup, run, test, experiment, and packaging commands; executable smoke-tested only on the build machine |
| Technical report PDF | MISSING | No final Section 9.2 report or exported report PDF exists |
| Final named ZIP | BLOCKED/MISSING | Registration numbers and section are unavailable; no final archive exists to audit |

## Twelve mandatory algorithm families

| # | Family | Production owner and functional role | Complexity documented/implemented |
|---:|---|---|---|
| 1 | BFS | `algorithms/bfs.py`; reachability and minimum-edge path in Track Explorer/validation | `O(V+E)` time, `O(V)` auxiliary space |
| 2 | DFS | `algorithms/dfs.py`; traversal, cycles, components, dead ends, bounded alternatives | Traversal `O(V+E)`; simple-path enumeration exponential but explicitly bounded |
| 3 | Dijkstra | `algorithms/shortest_paths.py`; optimal non-negative scalar and distance routes, gameplay replanning | `O((V+E) log V)` with custom binary heap |
| 4 | A* | `algorithms/shortest_paths.py`; heuristic route comparison and checkpoint legs | Dijkstra-comparable worst case; admissible lower bound/fallback zero and reopening supported |
| 5 | Dynamic programming | `algorithms/dp.py`; 0/1 Knapsack resource recommendations | `O(mB)` time and reconstruction space; pseudo-polynomial in budget |
| 6 | Greedy | `algorithms/greedy.py`; deterministic benefit/cost pickup heuristic | Dominated by manual ordering, `O(m²)` for the implemented insertion-style ordering |
| 7 | Backtracking | `generation/backtracking.py`; seeded constraint placement with pruning/retries | Exponential worst case; bounded retries and explicit pruning |
| 8 | Kruskal MST | `algorithms/mst.py`; undirected circuit backbone with union-find | `O(E log E)` |
| 9 | Heap/priority queue | `algorithms/heap.py`, `engine/events.py`, `algorithms/top_k.py`; event scheduling and top-k | Event insert/extract `O(log n)`, peek `O(1)`; top-k `O(n log k)` |
| 10 | Merge Sort | `algorithms/sorting.py`; primary championship ranking | `O(n log n)`, stable, `O(n)` extra space |
| 11 | Quick Sort | `algorithms/sorting.py`; alternate ranking with deterministic median-of-three/three-way partition | Average `O(n log n)`, worst `O(n²)` |
| 12 | Heap Sort | `algorithms/sorting.py`; third ranking implementation | `O(n log n)`, in-place, not stable |

The Algorithm Lab contains exactly these 12 entries and references the same
production callables/classes rather than duplicated demonstrations.

## Circuit inventory

| Circuit | Vertices | Edges | Checkpoints | Shortcuts | Directed edges | Difficulties | Validator |
|---|---:|---:|---:|---:|---:|---|---|
| Harbor Loop | 20 | 26 | 10 | 2 | 2 | 1–5 | PASS |
| Desert Switchbacks | 20 | 27 | 10 | 2 | 2 | 1–5 | PASS |
| Forest Ring | 20 | 27 | 10 | 2 | 2 | 1–5 | PASS |

Each circuit also contains two fuel stations, two nitro pickups, one explicit
dead-end vertex, branching/intersections, a cycle, alternative routes, dynamic
events, and a validator-approved fuel plan.

## Five screens

1. **Main Menu** — Quick Race, Championship, Algorithm Lab, Dashboard,
   instructions/settings, two/three laps, routing mode, and clean quit.
2. **Track Explorer / Route Planner** — actual circuit graph, selectable
   endpoints, BFS/DFS, Dijkstra/A*, alternatives, all four presets, exact
   metrics/cost, and DP/greedy pickup recommendations.
3. **Racing Screen** — four interpolated racers, laps/checkpoints, fuel/nitro,
   events/road states, time/finish/DNF, route selection, nitro, refuel, replan,
   and pause commands.
4. **Algorithm Lab** — all 12 production families with bounded traces,
   counters, step/play/pause/reset, and speed control.
5. **Championship Dashboard** — race history, points, standings, all three
   manual sorting methods, heap top-k, statistics, and champion.

Automated SDL dummy-video tests reach and operate all five. A person must still
complete `docs/MANUAL_PLAYTEST.md` on a real display.

## Headless championship evidence

A fresh deterministic two-lap championship completed all three circuits with
four finishers per race. The final standings were:

| Rank | Racer ID | Points | Wins | Sum of positions | Best fastest lap |
|---:|---:|---:|---:|---:|---:|
| 1 | 3 | 65 | 2 | 5 | 20.0300628491 |
| 2 | 0 | 61 | 1 | 5 | 20.0300628491 |
| 3 | 1 | 45 | 0 | 9 | 20.0300628491 |
| 4 | 2 | 39 | 0 | 11 | 29.5801356090 |

Champion: racer ID 3. Reconstructing and replaying the championship with the
same inputs produces identical snapshots, event batches, strategies, and
standings.

## Five experiment implementations

| Experiment | Algorithms/structure | Raw rows | Result |
|---:|---|---:|---|
| 1 | BFS vs DFS on sparse/denser graphs | 80 | Correctness and `O(V+E)` counters verified |
| 2 | Dijkstra vs A* across sizes/circuits/presets | 240 | Optimal scalar costs agree under documented conditions |
| 3 | DP vs greedy across items/budgets | 70 | Supplied and two added counterexamples; exhaustive small-instance checks pass |
| 4 | Custom event heap | 60 | Ordering, ties, cancellation, expiry, insertion/extraction metrics verified |
| 5 | Merge/Quick/Heap Sort and top-k | 400 | All rankings/top-k agree with the shared comparator |
| **Total** | | **850** | **Zero incorrect rows** |

Timestamps come from `time.perf_counter_ns()`; reports correctly avoid claiming
that nanosecond units imply nanosecond clock resolution.

## Remaining mandatory delivery work

1. Obtain the actual group member names, registration numbers, and section.
2. Produce the complete ten-part Section 9.2 technical report and export it to
   PDF; visually inspect every page, table, chart, formula, and reference.
3. Complete all 29 unchecked real-display/manual items in
   `docs/MANUAL_PLAYTEST.md`, including a human-completed manual-routing race.
4. Test the executable normally and with `--headless-smoke` on the intended
   demo/submission machine.
5. Create the correctly named registration/section ZIP, extract it into a fresh
   directory, check its manifest/integrity, smoke-test it, scan it, and submit
   it through the authorized Google Classroom account before the deadline.
6. Ensure every group member understands the implementation and attends the
   required demonstration/viva.

## Conclusion

There is no evidence of an unfinished mandatory game feature or failing
mandatory algorithm. The codebase, automated QA, experiments, and locally
tested executable are ready for manual release validation. The honest answer
to “is everything complete?” is therefore:

- **Game/code implementation: yes, under automated evidence.**
- **Complete assessed submission: no, until the report PDF, manual/external
  checks, identity-based ZIP, and submission actions are completed.**
