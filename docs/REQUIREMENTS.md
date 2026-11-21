# Requirements Traceability Matrix

Source: the complete `PROJECT_REQUIREMENTS.md` transcription, audited for Stage
1 on 18 November 2026. The Markdown specification remains authoritative; this
matrix summarizes it and does not override it.

Stage 9 final verdicts are recorded per mandatory ID in
`docs/FINAL_AUDIT.md` using only **PASS**, **FAIL**, **MISSING**, or
**BLOCKED**. Those verdicts supersede the lifecycle statuses below for final
acceptance. Unresolved work is consolidated in `docs/REMAINING_ISSUES.md`.

## Legend

- Classification: **Mandatory**, **Default/recommended**, or **Bonus**.
- Status: **Documented** means analysis is complete; **Skeleton** means runnable
  structure exists; **Implemented** means code and acceptance tests pass;
  **Partial** means an in-scope foundation exists but later integration remains;
  **Planned** belongs to a later stage; **Deferred optional** is a recommended
  extension not selected as mandatory scope; **External** requires people/
  submission action outside code.
- Test names beginning with `test_` are planned unless the status says Skeleton.

## Sections 1–7 and 9

| ID | Original section | Requirement | Class | Implementation owner | Verification/test | Status |
|---|---|---|---|---|---|---|
| R1-01 | 1 | Submit one correctly named ZIP through Google Classroom; one member submits. | Mandatory | Team / delivery | Final archive checklist and filename inspection | External |
| R1-02 | 1 | Group has at most three actual members; all contribute, understand implementation, and attend demo/viva. | Mandatory | Team | Contribution record and attendance | External |
| R1-03 | 1 | Supply functional executable, source, assets, setup/run instructions, report, and experimental results. | Mandatory | Whole project, `README.md`, `docs/`, packaging | executable/source/instructions/experiments PASS; technical report MISSING | MISSING |
| R1-04 | 1 | Check archive for missing/corrupt/malicious files and submission errors. | Mandatory | Delivery process | Clean extraction, hashes/import/test/package checks | External |
| R1-05 | 1 | Do not copy other groups' code; acknowledge permitted third-party libraries/assets. | Mandatory | Team/report | Attribution and source audit | External |
| R1-06 | 1 | Late work follows only official course policy; no invented exception. | Mandatory | Team | Submission-time check | External |
| R1-07 | 1 | Build a 2D top-down graph racing game with intersections, checkpoints, alternatives, shortcuts, services, obstacles, strategic resources, events, and deterministic opponents. | Mandatory | `models/`, `engine/`, `ui/`, `data/tracks/` | complete race plus five-screen UI integration tests | Implemented |
| R1-08 | 1 | Prioritize correct modelling, implementation/integration, complexity analysis, tests, and measurable results; no ML/RL. | Mandatory | Whole project | Architecture/import review, report and test audit | Documented |
| R1-09 | 1 | Provide 3 playable circuits, >=10 mandatory checkpoints and >=2 shortcuts each. | Mandatory | `data/tracks/`, `generation/validator.py` | `test_all_three_predefined_circuits_validate_and_are_distinct` | Implemented |
| R1-10 | 1 | Provide 1 human and at least 3 computer racers. | Mandatory | `models/race.py`, `engine/race.py` | four-racer full-race integration | Implemented |
| R1-11 | 1 | Provide 5 accessible GUI screens, 12 algorithm families, and 5 studies. | Mandatory | `ui/`, `algorithms/`, `experiments/` | UI/algorithm suites plus `tests/test_experiments.py`; standard export | Implemented |
| R1-12 | 1 | Every mandatory algorithm has a functional game role; Algorithm Lab calls the same implementation. | Mandatory | `algorithms/`, `engine/`, `generation/`, `ui/` | production-callable identity and bounded trace tests | Implemented |
| R2-01 | 2.1 Screen 1 | Main Menu starts Championship, Quick Race, or Algorithm Lab and exposes instructions/settings. | Mandatory | `ui/screens.py` | keyboard/mouse navigation and settings test | Implemented (manual visual pending) |
| R2-02 | 2.1 Screen 2 | Track Explorer/Route Planner shows graph, reachability, alternative paths, costs, comparisons, using BFS/DFS/Dijkstra/A*. | Mandatory | `ui/screens.py`, algorithms/routing | preset/alternative/planner integration test | Implemented (manual visual pending) |
| R2-03 | 2.1 Screen 3 | Racing Screen shows cars, roads, checkpoints, fuel, nitro, race time, dynamic events; integrates routing/resources/event heap. | Mandatory | `ui/screens.py`, `ui/rendering.py`, engine | complete UI race, route-choice and oil-state tests | Implemented (manual visual pending) |
| R2-04 | 2.1 Screen 4 | Algorithm Lab steps through current-track/data algorithms and counters using gameplay code. | Mandatory | `ui/lab.py`, production trace APIs | all 12 callable identities, bounded real traces and controls | Implemented (manual visual pending) |
| R2-05 | 2.1 Screen 5 | Dashboard shows results, standings, statistics, and top-k using all three sorts and priority queue. | Mandatory | `ui/screens.py`, championship engine | race history and cross-sort/top-k test | Implemented (manual visual pending) |
| R2-06 | 2.1 | All listed functionality remains accessible even if screens are combined visually. | Mandatory | `ui/` | all-five registry/navigation test plus manual checklist | Implemented (manual checklist pending) |
| R2-07 | 2.2 | Championship flow supports mode/circuit selection, inspection, race, results/points, common-comparator leaderboard updates, repeated races, and champion declaration. | Mandatory | `engine/`, `ui/` | UI flow and authoritative three-race engine tests | Implemented (manual visual pending) |
| R2-08 | 2.3 | Planning uses exploration/routing/resource recommendations; racing processes events/graph changes/rerouting; review uses sort/top-k. | Mandatory | `engine/`, `algorithms/`, `ui/` | Track Explorer production DP/greedy recommendations; race event/reroute and dashboard sort/top-k tests | Implemented |
| R2-09 | 2.3 | Expose strategic choices: short/difficult vs long/safe, nitro timing, shortcut value, refuelling, and closure recovery. | Mandatory | `engine/`, `ui/` | presets, alternatives, numbered routes and resource commands | Implemented (manual visual pending) |
| R3-01 | 3.1 | Represent each circuit as adjacency-list graph `G=(V,E)` with sparse `O(V+E)` storage. | Mandatory | `models/graph.py` | graph adjacency and sparse-structure tests | Implemented |
| R3-02 | 3.1 | Vertex has unique integer ID, coordinates, enumerated type, optional checkpoint order, and active service flag. | Mandatory | `models/graph.py` | boundary/model validation tests | Implemented |
| R3-03 | 3.1 | Edge has unique ID/references, endpoints, non-negative distance/baseTime/fuelCost, difficulty 1..5, Open/Blocked/Restricted status, shortcut and direction flags. | Mandatory | `models/graph.py` | edge validation parameter tests | Implemented |
| R3-04 | 3.1 | Undirected edges traverse both directions; directed edges are one-way. | Mandatory | `models/graph.py` | directed/undirected graph tests | Implemented |
| R3-05 | 3.1 | Block/unblock edges and activate/deactivate services without graph rebuild. | Mandatory | `models/graph.py` | topology-token dynamic-update tests | Implemented |
| R3-06 | 3.1 | Exclude Blocked edges; keep Restricted edges traversable with updated effective cost/time. | Mandatory | `models/graph.py`, `models/costs.py` | blocked/restricted routing and metric tests | Implemented |
| R3-07 | 3.2 | Racer record contains the specified identity, strategy, position, resource, lap/checkpoint, and time fields. | Mandatory | `models/race.py` | state/snapshot integration assertions | Implemented |
| R3-08 | 3.2 | RaceResult and ChampionshipEntry contain every specified result/standing field. | Mandatory | `models/championship.py` | scoring, timing, comparator and dashboard-history tests | Implemented |
| R3-09 | 3.2 | Event contains ID, type, trigger time, priority, insertion sequence, target, duration, cancelled state. | Mandatory | `models/events.py` | event validation/priority/queue tests | Implemented |
| R3-10 | 3.3 | Use documented normalized non-negative scalar `wdD+wtT+wfF+wrR+woO`; all weights non-negative. | Mandatory | `models/costs.py` | normalization/non-negativity/oracle tests | Implemented |
| R3-11 | 3.3 | Display exactly the same scalar cost optimized by routing. | Mandatory | `models/costs.py`, `ui/screens.py` | Track Explorer renders production route-result scalar values | Implemented |
| R3-12 | 3.3 | Provide Balanced, Speed, Economy, Safety presets with stated emphases and rationale. | Mandatory | `models/costs.py` | preset sum and route-selection tests | Implemented |
| R3-13 | 3.3 | At least one circuit chooses different routes under different presets. | Mandatory | `data/tracks/`, tests | `test_final_circuit_inventory_presets_and_optimal_routes` proves shipped Desert/Forest divergence | Implemented |
| R4-01 | 4.1 | Three distinct playable topologies include intersections, alternatives, >=1 cycle, >=1 dead end, several difficulties, fuel/nitro services, obstacles/closures, and multiple laps. | Mandatory | `data/tracks/`, `generation/validator.py` | topology, route, return, closure and fuel validation | Implemented |
| R4-02 | 4.2 | All racers start at start vertex with full fuel/configured nitro. | Mandatory | `engine/race.py` | four-racer initialization/full-race test | Implemented |
| R4-03 | 4.2 | Fixed laps; count lap only after checkpoints in order and lap boundary crossing. | Mandatory | `engine/race.py` | two-lap completion and transition tests | Implemented |
| R4-04 | 4.2 | Skipping a checkpoint cannot complete lap; racer must return and visit it in order. | Mandatory | shared checkpoint policy/race engine | shortcut skip leaves next checkpoint unchanged | Implemented |
| R4-05 | 4.2 | Shortcut requires open, legal edge; every car stays on graph edges. | Mandatory | `engine/race.py`, `engine/opponents.py` | directed route validation, closed-shortcut fallback, mid-edge progress | Implemented |
| R4-06 | 4.2 | Insufficient fuel stops car; no permitted refuel/recovery route yields DNF. | Mandatory | `engine/race.py` | human station wait/refuel, feasible station recovery, and explicit no-option DNF | Implemented |
| R4-07 | 4.2 | Finish by time, with exact ties broken by lower racer ID. | Mandatory | `engine/race.py` | deterministic finish-order replay | Implemented |
| R4-08 | 4.2 | If time limit exists, rank unfinished by laps, checkpoints, elapsed time, racer ID and state points policy. | Mandatory | `engine/race.py`, `engine/championship.py` | exact deadline, between-lap normalization, unfinished order/zero points | Implemented |
| R4-09 | 4.2 | Race uses 2 or 3 laps. | Default/recommended | `RaceConfig` | validated 2/3-lap configuration; two-lap full race | Implemented |
| R4-10 | 4.3 | Suggested defaults: fuel 100; edge use `fuelCost*(1+0.1*(difficulty-1))`; purchase <=40 with fixed positive-purchase stop time. | Default/recommended | `models/resources.py`, `engine/resources.py` | fuel formula/cap/5-second stop tests | Implemented |
| R4-11 | 4.3 | Suggested defaults: nitro capacity 3, active pickup collection, 1.5x speed 4 sec, one charge, 2x fuel for affected portion. | Default/recommended | `models/resources.py`, `engine/resources.py` | duration/cap/partial-edge penalty tests | Implemented |
| R4-12 | 4.3 | Same fuel/nitro rules for human and opponents; freeze/tell tuned values before tests. | Mandatory | shared `ResourceRules`, race engine | human/opponent traversal/refuel/nitro integration | Implemented |
| R4-13 | 4.3 | DP resources are discrete; document fractional scaling and state-space effect. | Mandatory | `algorithms/dp.py`, decisions/architecture | integer 0.1-second budget and state-count tests | Implemented |
| R4-14 | 4.4 | At least 3 deterministic opponents reproduce behavior for identical inputs; no learning/ML. | Mandatory | `engine/opponents.py` | frame-partition independent replay | Implemented |
| R4-15 | 4.4 Opponent 1 | Follow stored main route; on blockage fixed detour else wait/recover; first station below 25%. | Mandatory | `models/circuit.py`, `engine/race.py`, circuit validator | stored main/return/detour metadata, blocked-return detour, fuel-feasible station tests | Implemented |
| R4-16 | 4.4 Opponent 2 | Use designated shortcut when open/legal, else main route; first station below 25%. | Mandatory | `engine/opponents.py` | shortcut use/closed fallback and refuel tests | Implemented |
| R4-17 | 4.4 Opponent 3 | Choose minimum-distance available route, recompute on blockage, nearest reachable on-route station below 25%. | Mandatory | `engine/opponents.py`, Dijkstra | distance-only route/recompute and nearest-station logic | Implemented |
| R4-18 | 4.4 | All opponents obey checkpoints, fuel, boundaries; same explicit recovery policy and elapsed-time accounting for all unless stated. | Mandatory | `engine/race.py`, `engine/opponents.py` | shared movement/resources, multi-station fuel feasibility, relevant-event recovery | Implemented |
| R4-19 | 4.5 | Manual min-heap event queue keyed `(triggerTime, priority, insertionSequence)`; lower numbers first. | Mandatory | `algorithms/heap.py`, `engine/events.py` | exact triple-order test | Implemented |
| R4-20 | 4.5 | Support blockage (priority 1), shortcut toggle (2), oil spill (~20s, 3), speed restriction (~15s, 4), station availability (~30s, 5), nitro booster (~25s/until collected, 6). | Mandatory | `models/events.py`, `engine/events.py`, `engine/race.py` | six-event batch, expiry/overlap, and collection-before-expiry tests | Implemented |
| R4-21 | 4.5 | Apply same-time events in heap order before rerouting. | Mandatory | `engine/events.py` | complete same-time batch test | Implemented |
| R4-22 | 4.5 | Preserve overlapping effects independently; deterministic expiry; removing one retains others; define combination order. | Mandatory | `engine/events.py` | oil/speed overlap expiration tests | Implemented |
| R4-23 | 4.5 | Lazy cancellation; ignore cancelled event at heap top and explain memory trade-off. | Mandatory | `engine/events.py`, `algorithms/heap.py` | retained-storage/top-discard test | Implemented |
| R4-24 | 4.5 | Validate targets/current-state validity and give temporary effects clear/restore actions. | Mandatory | `engine/events.py`, validator | atomic invalid-target, documented idempotency, and restore tests | Implemented |
| R4-25 | 4.6 | Implement points table: 25,18,15,12,10,8,6,4,2,1 for positions 1..10. | Mandatory | `engine/championship.py` | all ten positions and >10 finishers test | Implemented |
| R4-26 | 4.6 | Define bonus points before tests. | Mandatory | decisions/scoring | documented zero-bonus scoring behavior | Implemented |
| R4-27 | 4.6 | Shared total championship order: points desc, wins desc, sum positions asc, best fastest lap asc, racer ID asc. | Mandatory | `engine/championship.py` | every tie level, missing lap, and final-ID tests | Implemented |
| R5-01 | 5.1 | BFS uses queue/visited/parent for reachability and minimum-edge path in `O(V+E)` time/`O(V)` auxiliary space. | Mandatory | `algorithms/bfs.py` | connected/disconnected/branch/singleton tests | Implemented |
| R5-02 | 5.1 | DFS supports traversal, cycles, components, dead ends in `O(V+E)` per traversal and bounded alternative simple paths. | Mandatory | `algorithms/dfs.py` | cyclic/component/dead-end/bound tests | Implemented |
| R5-03 | 5.1 | Allow any start/destination; show reachable checkpoints/unreachable results; support cycles, dead ends, branches, disconnected graph. | Mandatory | algorithms and Track Explorer | source/destination UI selection plus graph/search edge-case tests | Implemented |
| R5-04 | 5.1 | Use given definitions for dead end and alternative; document count/path-length bound because enumeration may be exponential. | Mandatory | `algorithms/dfs.py`, decisions | definition and bound tests | Implemented |
| R5-05 | 5.1 | BFS minimizes edges, not distance/cost; no unreachable crash/loop. | Mandatory | `algorithms/bfs.py` | BFS-vs-Dijkstra and unreachable tests | Implemented |
| R5-06 | 5.2 | Dijkstra gives optimal paths for non-negative scalar costs using suitable custom binary heap, target complexity `O((V+E)logV)`. | Mandatory | `algorithms/shortest_paths.py`, `algorithms/heap.py` | exhaustive small-graph oracle | Implemented |
| R5-07 | 5.2 | A* returns optimal cost under documented admissible heuristic/closed-set policy; use proven scalar lower bound or zero. | Mandatory | `algorithms/shortest_paths.py` | Dijkstra/oracle agreement and reopening test | Implemented |
| R5-08 | 5.2 | Route checkpoint-aware legs in order; replan from current state after closure/cost update; never skip remaining checkpoint. | Mandatory | `engine/checkpoints.py`, `engine/routing.py` | out-of-order pass and live-change tests | Implemented |
| R5-09 | 5.2 | Show distance, estimated time, exact cost, and compare >=2 candidates. | Mandatory | route results and Track Explorer | Dijkstra/A*/alternative/four-preset metrics rendered from production results | Implemented |
| R5-10 | 5.2 | Test source=target, unreachable, blocked, equal/zero costs, long route, immediate recalculation. | Mandatory | `tests/` | complete routing edge-case suite | Implemented |
| R5-11 | 5.2 | Export expanded vertices, relaxed edges, heap operations, path cost, runtime; do not require A* fewer expansions always. | Mandatory | `algorithms/shortest_paths.py`, `experiments/studies.py` | Experiment 2 raw/summary export and cost-agreement check | Implemented |
| R5-12 | 5.3 | 0/1 knapsack DP uses explicit integer scalar cost/budget, each item once, stated recurrence/base cases, reconstruction, `O(mB)` behavior. | Mandatory | `algorithms/dp.py` | exhaustive oracle/reconstruction/state-count tests | Implemented |
| R5-13 | 5.3 | Do not silently conflate fuel/time/nitro; recommendations obey route, capacity, availability, race rules. | Mandatory | `engine/resource_planner.py`, `engine/resources.py` | unavailable/unreachable/fuel/capacity rejection tests | Implemented |
| R5-14 | 5.3 | Greedy selects by benefit/cost, handles zero costs and deterministic ratio ties, stays feasible, and is not presented as optimal. | Mandatory | `algorithms/greedy.py` | zero/tie/feasibility tests | Implemented |
| R5-15 | 5.3 | Supplied budget-10 example yields greedy A=30 and DP B+C=48; add two more strict counterexamples. | Mandatory | `tests/test_selection.py` | all three explicit cases pass | Implemented |
| R5-16 | 5.3 | DP matches exhaustive search on small cases and documents state, recurrence, transitions, reconstruction, complexity. | Mandatory | `algorithms/dp.py`, tests/docs | parameterized independent exhaustive oracle | Implemented |
| R5-17 | 5.3 | Fixed-route refuelling DP with discrete fuel and `O(mC^2)` direct transitions. | Default/recommended extension | not selected in Stage 3 | explicitly retained as optional extension | Deferred optional |
| R5-18 | 5.4 | Backtracking generates constraint-satisfying placement; document exponential worst case and safe pruning rules. | Mandatory | `generation/backtracking.py`, builder | checkpoints/services/dead-end/obstacle, exact bound, failure/pruning tests | Implemented |
| R5-19 | 5.4 | Prim or Kruskal manually builds undirected MST from connected candidate graph; distinguish forest. | Mandatory | `algorithms/mst.py`, generation | independent MST oracle and disconnected-forest test | Implemented |
| R5-20 | 5.4 | Pipeline: vertices, candidate roads, MST, extra cycle/alternative/shortcut roads, backtracking placement, validate, bounded retry. | Mandatory | `generation/builder.py` | deterministic construction plus forced validator-rejection retry | Implemented |
| R5-21 | 5.4 | Add one-way roads only after MST and validate directed ordered checkpoint/return reachability, alternatives and feasible fuel plan. | Mandatory | `generation/builder.py`, `generation/validator.py` | all shipped circuit validation | Implemented |
| R5-22 | 5.4 | Reject invalid generated tracks; events deterministic; closure reroutes without race restart; disconnection never silently freezes. | Mandatory | generation/engine | candidate rejection plus live mid-edge/wait/recover tests | Implemented |
| R5-23 | 5.5 | Implement manual stable Merge Sort `O(nlogn)`/`O(n)` extra; manual Quick Sort with stated pivot/partition and worst `O(n^2)`; manual in-place Heap Sort `O(nlogn)`. | Mandatory | `algorithms/sorting.py` | random/sorted/reverse/duplicates/singleton/empty plus stability tests | Implemented |
| R5-24 | 5.5 | Top-k uses custom priority queue with stated `O(nlogk)` approach (or heapify/extract alternative). | Mandatory | `algorithms/heap.py`, `algorithms/top_k.py` | k=0/1/middle/n against full prefix | Implemented |
| R5-25 | 5.5 | Every sort/top-k uses identical Section 4.6 comparator; complete outputs agree, including racer-ID final tie. | Mandatory | algorithms/engine | independent oracle, cross-sort/top-k, final-ID tests | Implemented |
| R6-01 | 6 #1 | BFS: reachability and minimum-edge-count path. | Mandatory | `algorithms/bfs.py` | R5-01/R5-05 tests | Implemented |
| R6-02 | 6 #2 | DFS: traversal, cycles, components, bounded alternative paths. | Mandatory | `algorithms/dfs.py` | R5-02/R5-04 tests | Implemented |
| R6-03 | 6 #3 | Dijkstra: non-negative scalar optimal path. | Mandatory | `algorithms/shortest_paths.py` | R5-06 tests | Implemented |
| R6-04 | 6 #4 | A*: heuristic-guided optimal path. | Mandatory | `algorithms/shortest_paths.py` | R5-07 tests | Implemented |
| R6-05 | 6 #5 | Dynamic programming: 0/1 knapsack and/or refuelling. | Mandatory | `algorithms/dp.py` | R5-12/R5-16 tests | Implemented |
| R6-06 | 6 #6 | Greedy: benefit/cost pickup heuristic. | Mandatory | `algorithms/greedy.py` | R5-14/R5-15 tests | Implemented |
| R6-07 | 6 #7 | Backtracking: constraint-based generation/placement. | Mandatory | `generation/backtracking.py` | R5-18 tests | Implemented |
| R6-08 | 6 #8 | Implement one of Prim/Kruskal for undirected MST backbone. | Mandatory | `algorithms/mst.py` | R5-19 tests | Implemented |
| R6-09 | 6 #9 | Custom heap/priority queue for event scheduling and top-k. | Mandatory | `algorithms/heap.py`, `engine/events.py`, `algorithms/top_k.py` | event ordering/history tests, O(1) sequence membership, size-k comparator-heap tests | Implemented |
| R6-10 | 6 #10 | Merge Sort is primary championship ranking. | Mandatory | `algorithms/sorting.py` | R5-23/R5-25 tests | Implemented |
| R6-11 | 6 #11 | Quick Sort is alternate ranking/comparison. | Mandatory | `algorithms/sorting.py` | R5-23/R5-25 tests | Implemented |
| R6-12 | 6 #12 | Heap Sort is third ranking implementation. | Mandatory | `algorithms/sorting.py` | R5-23/R5-25 tests | Implemented |
| R6-13 | 6 | Report distinguishes assessed algorithms from supporting data structures. | Mandatory | report | final artifact scan in `docs/FINAL_AUDIT.md` | MISSING |
| R7-01 | 7 general | Use multiple sizes and repeated runs (recommended >=5 after warm-up); consistent runtime conditions; mean and useful median/stddev. | Mandatory + recommended count | `experiments/harness.py`, `experiments/output.py` | repetition validation; raw and summary export test | Implemented |
| R7-02 | 7 general | Same machine/build/interpreter/instances; exclude rendering/I/O/delays; state initialization boundary; correctness outside timing; publish raw data. | Mandatory | `experiments/harness.py`, `experiments/README.md` | setup-boundary test; config/environment/raw CSV exports | Implemented |
| R7-03 | Exp 1 | BFS/DFS: vary V/E sparse/dense; runtime, visited, examined; verify BFS/DFS correctness; discuss `O(V+E)`. | Mandatory | `experiments/studies.py::experiment_1`, `algorithms/dfs.py` | independent BFS-distance/Kahn-cycle checks; full DFS-analysis counter test; report table | Implemented |
| R7-04 | Exp 2 | Dijkstra/A*: multiple documented graphs; runtime, expanded, relaxed, heap ops, cost; equal optimum; discuss expansion variation. | Mandatory | `experiments/studies.py::experiment_2` | equal-cost precheck across sizes/circuits/presets; export test | Implemented |
| R7-05 | Exp 3 | DP/greedy: vary items/budget including supplied and >=2 counterexamples; benefit/items/runtime/state count; exhaustive oracle. | Mandatory | `experiments/studies.py::experiment_3` | three strict counterexamples and exhaustive small-instance prechecks | Implemented |
| R7-06 | Exp 4 | Event heap: vary events; insertion/extraction timing/ops; equal key parts, cancellation, expiration; verify tuple order. | Mandatory | `experiments/studies.py::experiment_4`, `engine/events.py` | tuple-order/cancellation/expiration/history checks; scalar-retention timing; export test | Implemented |
| R7-07 | Exp 5 | Sort/top-k: random/sorted/reverse/duplicates, varying n; runtime/comparisons; small k and k near n; common-comparator oracle. | Mandatory | `experiments/studies.py::experiment_5` | all methods checked against complete Merge ranking; export test | Implemented |
| R7-08 | 7 report format | Every study includes objective, environment, input generation, sizes, procedure, metrics, table/chart, interpretation, limitations, conclusion; separate theory from measurement. | Mandatory | `experiments/output.py`, generated `*_report.md` | required-heading/size/table/schema/statistics tests and tracked standard export | Implemented |
| R9-01 | 9.1 Graph | Cover singleton, disconnected, cyclic, branching, dead-end, directed, undirected graphs. | Mandatory | `tests/` | graph/DFS/BFS edge-case suite | Implemented |
| R9-02 | 9.1 Routing | Cover source=target, unreachable, blocked, equal cost, zero weight, live graph changes. | Mandatory | `tests/` | routing/shortest-path suite | Implemented |
| R9-03 | 9.1 Resources | Cover insufficient fuel, full tank, unavailable station, capacity, zero-cost pickup, infeasible plan. | Mandatory | `tests/test_selection.py`, `tests/test_resources.py` | complete Stage 3 resource edge-case suite | Implemented |
| R9-04 | 9.1 Events | Cover simultaneous/ties, cancellation, expiration, missing target, overlapping effects. | Mandatory | `tests/test_events.py` | complete Stage 4 event edge-case suite | Implemented |
| R9-05 | 9.1 Sorting | Cover empty/single, random, sorted, reverse, duplicate records with same comparator. | Mandatory | `tests/test_championship.py`, `tests/test_experiments.py` | manual-sort oracle/empty/singleton tests and four-distribution experiment checks | Implemented |
| R9-06 | 9.1 Integration | Cover complete race, multiple laps, ordered checkpoints, DNF, closure, standings. | Mandatory | race/championship tests | three complete snapshots aggregate; incomplete snapshot rejected atomically | Implemented |
| R9-07 | 9.2.1 | Report title page: project/course/section/members/registration numbers. | Mandatory | report/team | identity unavailable and report absent | BLOCKED |
| R9-08 | 9.2.2 | Report introduction and problem statement. | Mandatory | report | final artifact scan | MISSING |
| R9-09 | 9.2.3 | Report architecture and game flow. | Mandatory | report, `docs/ARCHITECTURE.md` | source material exists; final report section absent | MISSING |
| R9-10 | 9.2.4 | Report models, assumptions, normalization, game rules. | Mandatory | report, decisions | source material exists; final report section absent | MISSING |
| R9-11 | 9.2.5 | Report pseudocode, structures, correctness, complexity. | Mandatory | report | final artifact scan | MISSING |
| R9-12 | 9.2.6 | Report where each algorithm integrates into gameplay. | Mandatory | report, trace matrix | evidence exists; final report section absent | MISSING |
| R9-13 | 9.2.7 | Report testing strategy, cases, results. | Mandatory | report/tests | evidence exists; final report section absent | MISSING |
| R9-14 | 9.2.8 | Report all five studies with tables/charts/interpretation. | Mandatory | generated experiment reports; final report | standalone studies PASS; final report integration absent | MISSING |
| R9-15 | 9.2.9 | Report limitations, completed bonus challenges, future work. | Mandatory | report | final artifact scan | MISSING |
| R9-16 | 9.2.10 | Report conclusion and references/acknowledgements for permitted assets/libraries. | Mandatory | report | final artifact scan | MISSING |
| R9-17 | 9.3 | Deliver executable game and source. | Mandatory | packaging/whole project | PyInstaller executable returned 0 for packaged `--headless-smoke`; source present | PASS |
| R9-18 | 9.3 | Deliver required assets and installation/execution README. | Mandatory | original vector visuals, `README.md` | setup/run/test/experiment/package instructions and source audit | PASS |
| R9-19 | 9.3 | Deliver technical report PDF. | Mandatory | report | repository artifact scan | MISSING |
| R9-20 | 9.3 | Deliver integrated same-code algorithm visualization. | Mandatory | UI/algorithms | `test_final_five_screens_and_twelve_shared_algorithm_families` plus trace tests | PASS |
| R9-21 | 9.3 | Deliver experimental results and raw result files. | Mandatory | tracked `experiments/results/latest/` | 850-row standard raw export plus summaries/charts/environment/configuration | Implemented |
| R9-22 | 9.3 | Deliver one correctly named ZIP. | Mandatory | team/delivery | registration/section data and final archive unavailable | BLOCKED |
| S1-01 | Stage 1 prompt | Required folder/package skeleton, `main.py`, dependencies, `.gitignore`, README, minimal clean-quit Pygame window. | Mandatory for Stage 1 | repository root/packages/UI | `tests/test_smoke.py`, structure/import and packaged-entry checks | PASS |
| S1-02 | Stage 1 prompt | Use Python 3.12 environment and record installed versions truthfully. | Mandatory for Stage 1 | `.venv312`, progress report | Python/dependency version commands | PASS |
| S1-03 | Stage 1 prompt | Preserve `AGENTS.md` and `PROJECT_REQUIREMENTS.md`; do not parse PDF by default. | Mandatory for Stage 1 | repository process | Stage 9 source audit; Markdown resolved all requirements | PASS |
| S5-01 | Stage 5 prompt | Fixed-step simulation independent of frame partitioning with explicit same-time ordering. | Mandatory for Stage 5 | `engine/race.py` | identical replay plus non-grid event/arrival and exact-deadline regressions | Implemented |
| S5-02 | Stage 5 prompt | Human command API for route, replan, nitro and refuel; later UI consumes it. | Mandatory for Stage 5 | `models/race.py`, `engine/race.py` | route/checkpoint, nitro and refuel command tests | Implemented |
| S5-03 | Stage 5 prompt | Headless four-racer multi-lap demonstration covering opponents, events, recovery, finish and DNF. | Mandatory for Stage 5 | `run_headless_demo`, tests | complete Harbor race and focused scenarios | Implemented |
| S6-01 | Stage 6 prompt | Complete points table, Section 4.2 finish order, and documented unfinished policy. | Mandatory for Stage 6 | `engine/championship.py` | points/finish/unfinished and between-lap deadline tests | Implemented |
| S6-02 | Stage 6 prompt | One total comparator shared by three manual sorts and heap top-k. | Mandatory for Stage 6 | `algorithms/sorting.py`, `algorithms/top_k.py`, championship engine | oracle and cross-method equality tests | Implemented |
| S6-03 | Stage 6 prompt | Aggregate three races and declare the champion using specified tie-breaks. | Mandatory for Stage 6 | `Championship` | synthetic and authoritative-snapshot three-race tests | Implemented |
| S7-01 | Stage 7 prompt | Five keyboard/mouse accessible Pygame screens share authoritative models, engines and consistent vector layout. | Mandatory for Stage 7 | `ui/app.py`, `ui/screens.py`, `ui/rendering.py` | all-five draw/navigation and flow tests; manual checklist pending | Implemented (manual visual pending) |
| S7-02 | Stage 7 prompt | Track Explorer and Racing Screen expose required graph/routes/metrics, interpolated racers, resources, events and usable commands. | Mandatory for Stage 7 | UI plus routing/race engine | preset/alternative, route-choice, oil and complete-race tests | Implemented (manual visual pending) |
| S7-03 | Stage 7 prompt | Algorithm Lab exposes all 12 families with bounded playback, controls, intermediate state, counters and final results using production implementations. | Mandatory for Stage 7 | `ui/lab.py`, optional production trace hooks | identity/trace/control tests | Implemented (manual visual pending) |
| S7-04 | Stage 7 prompt | Dashboard exposes per-race results, standings, all sorts, top-k and champion. | Mandatory for Stage 7 | dashboard/championship engine | race-history and cross-method tests | Implemented (manual visual pending) |
| S7-05 | Stage 7 prompt | Add screen/navigation tests and an honest manual play-test checklist. | Mandatory for Stage 7 | `tests/test_ui.py`, `docs/MANUAL_PLAYTEST.md` | dummy-driver suite passes; real-display boxes unchecked | Implemented; manual execution pending |

## Section 8 — advanced challenges (separate bonus scope)

Section 8 explicitly labels these extension/bonus unless the instructor says
otherwise. No such instruction is available. The mandatory MST and
backtracking algorithms remain core requirements through Sections 5.4 and 6,
even if automatic generation as a polished user-facing feature is not selected.

| ID | Original section | Bonus requirement | Class | Implementation owner | Verification/test | Status |
|---|---|---|---|---|---|---|
| B8-01 | 8 Challenge 1 | Automatic circuit generation using MST backbone, extra edges and constrained placement; show an invalid candidate rejected and explain it. | Bonus | `generation/`, UI/report | generator validation demo/test | Not selected |
| B8-02 | 8 Challenge 2 | Multi-objective route comparison across all four presets; explain scalarization limitation and demonstrate weight-driven route change. | Bonus (core preset/cost pieces still mandatory in 3.3) | engine/UI/report | multi-preset scenario | Not selected |
| B8-03 | 8 Challenge 3 | Efficient live heap top-k, compare full sort, display leaders, explain effect of k/n. | Bonus (core top-k still mandatory in 5.5/6/7) | algorithms/UI/experiments | live analytics integration test | Not selected |

## Stage 1 coverage summary

- All 12 algorithm families are individually mapped as R6-01 through R6-12.
- All five screens are mapped as R2-01 through R2-05.
- All five experiments are mapped as R7-03 through R7-07.
- Circuit topology/content is mapped in R1-09, R3-01..06, and R4-01.
- Racer, race, fuel/nitro, opponent, event, scoring, and tie rules are mapped in
  R4-02 through R4-27.
- Section 9 edge cases, report sections, and deliverables are explicitly mapped.
- Section 8 is separated above and is not silently promoted to mandatory scope.

Test-infrastructure evidence: `pytest.ini` keeps pytest temporary and cache
artifacts in ignored project-local directories, avoiding Windows account/ACL
conflicts without changing the mandatory test coverage mapped above. The
post-repair full regression result is recorded in `docs/PROGRESS.md`.

Final refreshed evidence is consolidated in
`docs/FINAL_IMPLEMENTATION_REPORT.md`. The authoritative 14-page PDF was read
in full during that refresh; matrix verdicts remain unchanged: mandatory code,
tests, experiments and local executable evidence pass, while the Section 9.2
technical report/PDF and final identity-based archive remain unresolved.
