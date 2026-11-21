# Stage 9 Final Mandatory-Requirement Audit

Audit date: 21 November 2026. The complete `PROJECT_REQUIREMENTS.md` was read
for this audit. In the final independent refresh, all 14 pages of `Project.pdf`
were also extracted and read at the user's request; no substantive conflict
with the Markdown transcription was found. See
`docs/FINAL_IMPLEMENTATION_REPORT.md` for the consolidated implementation and
deliverable report.

## Verdict definitions

- **PASS** — implementation or artifact was inspected and supported by an
  executable test, generated evidence, or an explicit source audit.
- **FAIL** — evidence proves the delivered behavior contradicts the requirement.
- **MISSING** — the required artifact or integration does not exist.
- **BLOCKED** — verification needs unavailable team identity, external
  submission action, or real-display human observation.

Module existence alone is never used as PASS evidence. Default/recommended and
Section 8 bonus rows remain classified separately in `docs/REQUIREMENTS.md` and
are not promoted into this mandatory matrix.

## Evidence catalog

| Key | Reproducible evidence |
|---|---|
| E01 | `tests/test_final_audit.py`: three validated circuits, preset route divergence on shipped circuits, checkpoint-aware Dijkstra/A* equality for every circuit/preset, exact five-screen/12-family inventory, and two identical complete three-race championships. |
| E02 | `tests/test_ui.py`: all five screens, keyboard/mouse navigation, settings, route planner, complete UI race, dynamic rendering state, production Lab traces, dashboard/sorts/top-k, and clean quit under SDL dummy video. |
| E03 | `tests/test_graph_models.py`, `tests/test_graph_search.py`, `tests/test_routing.py`, `tests/test_costs.py`: graph validation, all search/routing edge cases, normalized shared costs, admissible A*, checkpoint progression and live graph changes. |
| E04 | `tests/test_race_engine.py`: four racers, two/three laps, strategies, commands, fuel/nitro, checkpoint legality, closures, same-time boundaries, recovery/DNF and frame-independent replay. |
| E05 | `tests/test_selection.py`, `tests/test_resources.py`, `engine/resource_planner.py`, and Track Explorer assertions in `tests/test_ui.py`: DP/greedy correctness, feasibility and actual planning-screen integration. |
| E06 | `tests/test_events.py`: exact priorities/order, lazy cancellation, target validation, expiry, overlap and collection semantics. |
| E07 | `tests/test_generation.py` and `generation/validator.py`: manual Kruskal/backtracking roles, deterministic retry, invalid rejection and all circuit topology/resource constraints. |
| E08 | `tests/test_championship.py`: complete points table, unfinished policy, every comparator tie-break, three manual sorts, top-k and authoritative three-race aggregation. |
| E09 | `tests/test_experiments.py` and tracked `experiments/results/latest/`: five studies, 850 raw rows, summaries, environment/configuration, charts and structured reports. |
| E10 | `ui/lab.py::LAB_ALGORITHMS`, `tests/test_ui.py`, and `tests/test_final_audit.py`: all 12 entries reference the production callable/class and expose bounded real traces. |
| E11 | `dist/SmartRacingChampionship.exe`, SHA-256 `22E225C9D8946603BD4882EE018394ED4272C011D07F192153A6267D77898536`; built with PyInstaller 6.22.3 and locally returned exit 0 for `--headless-smoke`. |
| E12 | Source audit: no Pygame imports in `algorithms/`, `models/`, `engine/`, or `generation/`; no `heapq`, NetworkX, `sorted()` or `.sort()` substitution in assessed algorithms; architecture/decisions document complexity and rules. |
| E13 | Repository artifact scan: no final technical-report PDF or complete report source/sections are present. |
| E14 | `docs/MANUAL_PLAYTEST.md`: real-display checks are explicitly unchecked; automated dummy-video behavior is distinguished from visual usability. |
| E15 | Team names, registration numbers, section, contribution/attendance evidence, submission account and final archive name are unavailable. |
| E16 | `README.md`, `requirements.txt`, `tests/test_smoke.py`, Python 3.12.10, pygame-ce 2.5.8, pytest 9.2.0, Matplotlib 3.11.2 and PyInstaller 6.22.3. |

## Mandatory matrix

### Section 1

| ID | Verdict | Evidence and reason |
|---|---|---|
| R1-01 | BLOCKED | E15: exact group-based ZIP name and Classroom submission require user identity/action. |
| R1-02 | BLOCKED | E15: group size, contribution, understanding and attendance are human facts unavailable to code audit. |
| R1-03 | MISSING | E09/E11/E16 prove code, executable, instructions and experiments; E13 proves the mandatory technical report is absent. |
| R1-04 | BLOCKED | No final named archive exists to extract, scan and compare against its manifest. |
| R1-05 | BLOCKED | E12 finds no prohibited library substitution or external assets, but originality and final acknowledgements require team/report evidence. |
| R1-06 | BLOCKED | Submission timing and official late-policy compliance are external future actions. |
| R1-07 | PASS | E01, E02, E04 and E07 exercise the integrated graph-racing game and dynamic mechanics. |
| R1-08 | PASS | E03–E12 verify modelling, manual algorithms, integration, complexity documentation, tests/results and absence of ML/RL. |
| R1-09 | PASS | E01/E07 verify three distinct valid circuits, each with at least ten checkpoints and two shortcuts. |
| R1-10 | PASS | E01/E04 verify one human plus three deterministic opponents. |
| R1-11 | PASS | E01/E02/E09/E10 verify five screens, twelve families and five studies. |
| R1-12 | PASS | E02/E05/E07/E08/E10 verify production integration; DP/greedy recommendations are now invoked by Track Explorer rather than only the Lab. |

### Section 2

| ID | Verdict | Evidence and reason |
|---|---|---|
| R2-01 | PASS | E02 verifies Main Menu modes, settings, keyboard and mouse actions. |
| R2-02 | PASS | E02/E03/E05 verify graph exploration, alternatives, exact costs, presets and resource recommendations. |
| R2-03 | PASS | E02/E04/E06 verify racers, roads, resources, time, events and commands. |
| R2-04 | PASS | E02/E10 verify stepping/counters/final results using production implementations. |
| R2-05 | PASS | E02/E08 verify results/history/statistics, all sorts and heap top-k. |
| R2-06 | PASS | E02 reaches and draws all five registered screens. |
| R2-07 | PASS | E02/E08 verify selection-to-race-to-results flow and three-race champion logic. |
| R2-08 | PASS | E02/E05/E06/E08 verify planning, race updates and review algorithms in user-facing workflows. |
| R2-09 | PASS | E02/E04/E05 expose route/preset, shortcut, nitro, refuel and closure-recovery choices. |

### Section 3

| ID | Verdict | Evidence and reason |
|---|---|---|
| R3-01 | PASS | E03 verifies adjacency-list sparse graph storage. |
| R3-02 | PASS | E03 verifies every vertex field and boundary validation. |
| R3-03 | PASS | E03 verifies every edge field/range/status/direction flag. |
| R3-04 | PASS | E03 verifies one-way and two-way traversal. |
| R3-05 | PASS | E03 verifies topology-preserving dynamic status/service updates. |
| R3-06 | PASS | E03 verifies blocked exclusion and restricted effective costs. |
| R3-07 | PASS | E04 verifies authoritative racer state/snapshots contain required data. |
| R3-08 | PASS | E08 verifies race performance/award/standing fields and dashboard history. |
| R3-09 | PASS | E06 verifies all event record fields and priorities. |
| R3-10 | PASS | E03 verifies normalized non-negative scalar cost and references. |
| R3-11 | PASS | E02/E03 verify UI values come directly from the same `CostModel` route results. |
| R3-12 | PASS | E02/E03 verify all four documented presets and weight emphases. |
| R3-13 | PASS | E01 proves Desert Switchbacks and Forest Ring change checkpoint routes across presets. |

### Section 4

| ID | Verdict | Evidence and reason |
|---|---|---|
| R4-01 | PASS | E01/E07 verify every required topology, service, obstacle, closure and lap property. |
| R4-02 | PASS | E04 verifies full-fuel/configured-nitro initialization at Start. |
| R4-03 | PASS | E04 verifies ordered checkpoints and lap boundaries over two/three laps. |
| R4-04 | PASS | E03/E04 verify out-of-order visits receive no credit. |
| R4-05 | PASS | E03/E04 verify legal open shortcuts and edge-only motion. |
| R4-06 | PASS | E04/E05 verify stop, feasible refuel recovery and explicit DNF. |
| R4-07 | PASS | E04/E08 verify time order and racer-ID exact-tie break. |
| R4-08 | PASS | E04/E08 verify deadline order and zero-point unfinished policy. |
| R4-12 | PASS | E04/E05 verify common human/opponent fuel and nitro rules. |
| R4-13 | PASS | E05 verifies integer scalar budget, unit scaling and DP state counts. |
| R4-14 | PASS | E01/E04 verify three deterministic, replayable opponent strategies. |
| R4-15 | PASS | E04/E07 verify fixed main/return/detour and first feasible station behavior. |
| R4-16 | PASS | E04 verifies shortcut-first use and fallback/refuel behavior. |
| R4-17 | PASS | E04 verifies distance-only recomputation and nearest feasible station behavior. |
| R4-18 | PASS | E04 verifies shared checkpoints/resources/recovery/elapsed-time rules. |
| R4-19 | PASS | E06 verifies the manual heap's exact event key. |
| R4-20 | PASS | E06 verifies all six types, priorities and default-duration semantics. |
| R4-21 | PASS | E04/E06 verify full same-time batches before rerouting. |
| R4-22 | PASS | E06 verifies independent overlap and deterministic aggregation/expiry. |
| R4-23 | PASS | E06 verifies lazy cancellation and retained-storage trade-off. |
| R4-24 | PASS | E06/E07 verify target/current-state validation and clear/restore effects. |
| R4-25 | PASS | E08 verifies all ten point values and fields beyond tenth. |
| R4-26 | PASS | E08 and `docs/DECISIONS.md` verify zero bonus points were frozen before scoring tests. |
| R4-27 | PASS | E08 verifies the one total comparator through final racer ID. |

### Section 5

| ID | Verdict | Evidence and reason |
|---|---|---|
| R5-01 | PASS | E03 verifies BFS queue/visited/parent behavior and bounds. |
| R5-02 | PASS | E03 verifies DFS traversal/cycles/components/dead ends and bounded paths. |
| R5-03 | PASS | E02/E03 verify selectable endpoints, reachability and all graph shapes. |
| R5-04 | PASS | E03/E12 verify dead-end/alternative definitions and explicit bounds. |
| R5-05 | PASS | E03 verifies minimum-edge versus weighted paths and unreachable behavior. |
| R5-06 | PASS | E03 verifies manual-heap Dijkstra against an independent oracle. |
| R5-07 | PASS | E01/E03 verify admissible/reopening A* and optimal-cost equality. |
| R5-08 | PASS | E01/E03/E04 verify ordered route legs and live replanning. |
| R5-09 | PASS | E02/E03 display distance, time, fuel, exact cost and multiple candidates/presets. |
| R5-10 | PASS | E03 covers every listed route edge case. |
| R5-11 | PASS | E09 exports runtime, expanded/relaxed/heap counters and path cost. |
| R5-12 | PASS | E05 verifies 0/1 recurrence, reconstruction, integer state and O(mB) counts. |
| R5-13 | PASS | E05 and Track Explorer integration keep scalar budget separate from physical feasibility. |
| R5-14 | PASS | E05 verifies ratio order, zero costs, ties and feasibility. |
| R5-15 | PASS | E05 verifies supplied 30/48 and two additional strict losses. |
| R5-16 | PASS | E05/E09 verify DP against exhaustive search and document recurrence/complexity. |
| R5-18 | PASS | E07 verifies bounded, seeded, pruned constraint placement and failure. |
| R5-19 | PASS | E07 verifies manual Kruskal/union-find and explicit forest. |
| R5-20 | PASS | E07 verifies the complete MST/extras/backtracking/validation/retry pipeline. |
| R5-21 | PASS | E01/E07 verify post-MST directions, ordered reachability, return, alternatives and fuel. |
| R5-22 | PASS | E04/E07 verify rejection, deterministic events, rerouting and explicit recovery/DNF. |
| R5-23 | PASS | E08 verifies manual Merge/Quick/Heap Sort behavior, stability and stated bounds. |
| R5-24 | PASS | E08 verifies custom-heap O(n log k) top-k for all boundary k values. |
| R5-25 | PASS | E08 verifies one comparator, complete agreement and final-ID tie. |

### Sections 6 and 7

| ID | Verdict | Evidence and reason |
|---|---|---|
| R6-01 | PASS | E03/E10: BFS production role and shared Lab identity. |
| R6-02 | PASS | E03/E07/E10: DFS production validation/planner role and shared Lab identity. |
| R6-03 | PASS | E01/E03/E04/E10: Dijkstra routing/gameplay role. |
| R6-04 | PASS | E01/E02/E03/E10: A* route comparison role. |
| R6-05 | PASS | E05/E10: DP resource recommendation role. |
| R6-06 | PASS | E05/E10: greedy resource recommendation role. |
| R6-07 | PASS | E07/E10: backtracking circuit-placement role. |
| R6-08 | PASS | E07/E10: Kruskal circuit-backbone role. |
| R6-09 | PASS | E06/E08/E10: event scheduling and top-k roles. |
| R6-10 | PASS | E08/E10: primary Merge ranking role. |
| R6-11 | PASS | E08/E10: alternate Quick ranking role. |
| R6-12 | PASS | E08/E10: third Heap ranking role. |
| R6-13 | MISSING | E13: no final technical report exists to distinguish algorithms from supporting structures. |
| R7-01 | PASS | E09 verifies fixed seeds, warm-up, five runs and mean/median/stddev. |
| R7-02 | PASS | E09 verifies common environment/instances, timing boundaries and raw publication. |
| R7-03 | PASS | E09 verifies BFS/DFS cases, counters, oracles and O(V+E) discussion. |
| R7-04 | PASS | E01/E09 verify circuits/sizes/presets, counters, optimal equality and expansion cases. |
| R7-05 | PASS | E05/E09 verify all DP/greedy experiment requirements. |
| R7-06 | PASS | E06/E09 verify event counts/timing/order/cancellation/expiration. |
| R7-07 | PASS | E08/E09 verify distributions, comparisons and small/near-n top-k. |
| R7-08 | PASS | E09 verifies every required report section, table/chart and theory separation. |

### Section 9

| ID | Verdict | Evidence and reason |
|---|---|---|
| R9-01 | PASS | E03 covers every graph case. |
| R9-02 | PASS | E03 covers every routing case. |
| R9-03 | PASS | E05 covers every resource case. |
| R9-04 | PASS | E06 covers every event case. |
| R9-05 | PASS | E08/E09 cover empty/singleton and all four ranking distributions. |
| R9-06 | PASS | E01/E04/E08 cover complete races, laps, checkpoints, DNF, closure and standings. |
| R9-07 | BLOCKED | E13/E15: no report title page and required identity/section values are unavailable. |
| R9-08 | MISSING | E13: no final report introduction/problem-statement section. |
| R9-09 | MISSING | `docs/ARCHITECTURE.md` has source material, but E13 confirms no final report section. |
| R9-10 | MISSING | `docs/DECISIONS.md` has source material, but E13 confirms no final report section. |
| R9-11 | MISSING | E13: no final pseudocode/data-structure/correctness/complexity report section. |
| R9-12 | MISSING | Traceability contains integration evidence, but E13 confirms no final report section. |
| R9-13 | MISSING | Tests/results exist, but E13 confirms no final testing report section. |
| R9-14 | MISSING | E09 provides five standalone study reports; E13 confirms they are not integrated into the mandatory technical report. |
| R9-15 | MISSING | E13: no final limitations/bonus/future-work report section. |
| R9-16 | MISSING | E13: no final conclusion/references/acknowledgements section. |
| R9-17 | PASS | E11 verifies the locally functional Windows executable and source is present. |
| R9-18 | PASS | E16 provides dependency, setup, run, test, experiment and package instructions; visuals are original vectors with no external asset files. |
| R9-19 | MISSING | E13: no technical-report PDF exists. |
| R9-20 | PASS | E02/E10 verify integrated same-code visualization. |
| R9-21 | PASS | E09 verifies tracked raw results and all supporting artifacts. |
| R9-22 | BLOCKED | E15: exact filename and final ZIP require group registration numbers/section and user delivery action. |

### Stage prompt acceptance rows

| ID | Verdict | Evidence and reason |
|---|---|---|
| S1-01 | PASS | E16 verifies structure, entry point, dependencies, ignore rules, README and clean one-frame quit. |
| S1-02 | PASS | E16 records actual Python/dependency versions. |
| S1-03 | PASS | Source audit confirms `AGENTS.md` and `PROJECT_REQUIREMENTS.md` remain present; PDF was not parsed. |
| S5-01 | PASS | E01/E04 verify fixed-step/frame-independent and same-time ordering. |
| S5-02 | PASS | E02/E04 verify route/nitro/refuel/replan command integration. |
| S5-03 | PASS | E01/E04 verify four-racer, multi-lap, events, recovery, finish and DNF headlessly. |
| S6-01 | PASS | E08 verifies points, finish ordering and unfinished policy. |
| S6-02 | PASS | E08 verifies the shared comparator across all sorts/top-k. |
| S6-03 | PASS | E01/E08 verify three-race aggregation and champion. |
| S7-01 | PASS | E02 verifies five screens, consistent layout and keyboard/mouse operation under dummy video; subjective real-display QA is separately BLOCKED below. |
| S7-02 | PASS | E02/E04/E05 verify planner/race data, events and commands. |
| S7-03 | PASS | E02/E10 verify all families, traces, controls and bounded playback. |
| S7-04 | PASS | E02/E08 verify race history, standings, sorts, top-k and champion. |
| S7-05 | PASS | E02/E14 verify automated navigation tests and an honest manual checklist. |

## Manual and external QA gates

| Gate | Verdict | Evidence/action needed |
|---|---|---|
| Real-display GUI usability | BLOCKED | E14. A user must execute every unchecked item and record tester/date/environment/outcome. Dummy-video tests prove behavior, not readability, scaling or input feel. |
| Cross-machine executable compatibility | BLOCKED | E11 proves only the build machine. Test on the actual submission/demo machine before claiming portability. |
| Technical report completion | MISSING | E13. Produce the Section 9.2 report and PDF; team identity is needed for the title page. |
| Final ZIP/submission audit | BLOCKED | E15. After report/manual evidence, build the correctly named archive, extract it cleanly, rerun smoke/tests, scan it and submit through the authorized account. |

## Audit conclusion

No mandatory implementation/test requirement is currently marked FAIL. The
game, algorithms, integration, experiments and locally tested executable have
PASS evidence. The project as a whole is **not submission-complete** because
the mandatory technical report/PDF is MISSING and identity/manual/archive gates
are BLOCKED. This audit therefore does not claim full project completion.
