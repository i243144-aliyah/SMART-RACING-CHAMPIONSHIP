# Project Progress

## Current stage

Stage 9 — final mandatory audit and integration QA complete; project remains not submission-complete because report/manual/team/archive gates are unresolved.

## Completed in Stage 1

- Audited the complete `PROJECT_REQUIREMENTS.md` transcription (Sections 1–9).
- Created the requirement traceability matrix, bonus separation, decision
  register, and architecture plan.
- Created the required package/data/test/documentation boundaries.
- Added a minimal Pygame clean-quit application shell and smoke tests.
- Added dependency and setup/run/test documentation.

## Completed in Stage 2

- Added validated immutable Vertex/Edge records and deterministic sparse
  adjacency-list graph storage with directed/undirected roads.
- Added topology-preserving edge status and service availability updates.
- Added the shared normalized non-negative cost model, raw effective metrics,
  four presets, and documented reference units/restriction factor.
- Implemented manual binary min-heap, BFS, DFS analysis/bounded alternatives,
  Dijkstra, and reopening-capable A* with optional trace/counters.
- Added checkpoint-aware routing through ordered remaining checkpoints and the
  finish/lap boundary using one shared checkpoint-credit policy.
- Added independent exhaustive small-graph optimal-cost checks and graph,
  search, cost, trace, checkpoint, and replanning test suites.

## Completed in Stage 3

- Implemented exact 0/1 Knapsack DP with integer state, reconstruction,
  deterministic ties, and state counts.
- Implemented deterministic benefit/cost greedy selection with explicit zero-
  cost and equal-ratio handling.
- Added one authoritative `ResourceRules` model and shared difficulty-adjusted
  fuel consumption for routing and simulation.
- Added refuelling validation, nitro collection/activation, partial-edge and
  cross-edge nitro time/fuel calculation, and legal-route resource simulation.
- Added conservative route-aware pickup recommendations using an explicit
  detour-time scalar budget while keeping fuel and nitro capacity as separate
  feasibility constraints.
- Added the supplied greedy counterexample, two new strict counterexamples,
  independent exhaustive DP checks, and resource/routing integration tests.

## Completed in Stage 4

- Generalized the manual binary min-heap key for deterministic event triples
  while preserving its existing shortest-path use.
- Added all six exact-priority event types, validated targets, complete
  same-time batching, lazy cancellation, explicit expiry events, and
  independently reversible overlapping edge/service effects.
- Implemented manual Kruskal with union-find and an explicit disconnected
  minimum-forest result.
- Implemented seeded, node-bounded and retry-bounded backtracking placement
  with uniqueness, degree, spacing, and safe forward-domain pruning.
- Built Harbor Loop, Desert Switchbacks, and Forest Ring through the mandatory
  MST/backtracking construction path. Each has 20 vertices, ten ordered
  checkpoints, at least two directed shortcuts, services, branching, a cycle,
  a structural dead end, alternatives, varied difficulty, and six events.
- Added one shared validator for topology, directed checkpoint/lap routes,
  alternatives, fuel feasibility, event targets, MST records, and scheduled
  closure recovery. All shipped circuits pass it.

## Completed in Stage 5

- Added authoritative race configuration, human commands, mutable racer state,
  and immutable snapshots with vertex/edge progress, route, resources,
  checkpoint/lap progress, timing, finish, waiting, and DNF fields.
- Added a rendering-independent engine using a rational frame accumulator and
  fixed simulation ticks subdivided at commands, events, stops, arrivals, and
  the deadline. Same-time ordering is commands, complete event batches,
  ID-ordered arrivals, route decisions, then synchronous motion/resources.
- Integrated the existing checkpoint planner, Dijkstra, event heap, overlap
  effects, resource calculations, station/pickup rules, and graph models rather
  than duplicating them in the simulation.
- Implemented one human plus fixed-main, shortcut-first, and minimum-distance
  opponents with deterministic blockage fallback and below-25% station rules.
- Implemented graph-edge-only motion, partial-edge nitro time/fuel, ordered
  checkpoints, two/three-lap transitions, mid-edge closure completion,
  rerouting, visible waiting/recovery, time-limit termination, finish ties, and
  explicit fuel/unreachable DNF.
- Added `run_headless_demo` and integration scenarios for complete races,
  frame-partition replay, skipped checkpoints, closures, recovery, shortcut
  fallback, refuelling, nitro, simultaneous events, finish, and DNF.

## Completed in Stage 6

- Added validated race-performance, award, scored-race, and championship-
  standing records plus a `RaceSnapshot` adapter.
- Implemented Section 4.2 race ordering and the complete
  `25,18,15,12,10,8,6,4,2,1` points table. Unfinished racers receive zero
  points and contribute `field size + 1` to the finishing-position sum.
- Implemented the single total championship comparator: points, wins, finish-
  position sum, best fastest lap, and racer ID. Missing fastest laps rank as
  positive infinity.
- Implemented manual stable Merge Sort, median-of-three three-way Quick Sort,
  and in-place Heap Sort with comparator-call counters.
- Added a comparator-driven custom binary heap and size-`k` `O(n log k)` top-k
  retrieval using the same total order as all sorts.
- Added an authoritative three-race `Championship` aggregator with stable-
  roster validation, standings through all three algorithms, top-k, and final
  champion declaration.
- Added independent built-in-sort oracle tests for random, sorted, reverse,
  duplicate-heavy, empty, singleton, exact-tie and final-ID cases, plus
  synthetic and real headless three-race championship integration.

## Completed in Stage 7

- Replaced the launch shell with a five-screen Pygame-ce manager: Main Menu,
  Track Explorer/Route Planner, Racing, Algorithm Lab, and Championship
  Dashboard, with shared high-contrast layout and keyboard/mouse controls.
- Added instructions/settings for two/three laps and manual/automatic human
  routing, plus clean navigation and exit.
- Added scaled vector circuit rendering, selectable source/destination and DFS
  alternatives, BFS reachability, Dijkstra/A* results, exact route metrics and
  all four cost presets.
- Added interpolated four-car race rendering, resource/lap/checkpoint/timing
  state, descriptive event feedback, distinct blocked/restricted/oil/shortcut
  styles, and numbered/clickable legal route choices.
- Added bounded Algorithm Lab playback for all 12 families using registered
  production callables. Optional trace sinks now expose real DP, greedy,
  backtracking, Kruskal and sorting intermediate states without changing their
  no-trace gameplay/generation paths.
- Added per-race Dashboard history, all three ranking methods, top-k controls,
  aggregate statistics and champion display.
- Added dummy-driver navigation/flow tests and an explicit real-display manual
  checklist. The checklist remains honestly unchecked; visual usability has
  not been manually observed in this environment.

## Stage 6 verification — 19 November 2026

Executed with `.venv312\Scripts\python.exe` (Python 3.12.10):

| Check | Actual result |
|---|---|
| Focused championship/sort/top-k suite | **17 passed in 1.17s** |
| Full regression suite | **113 passed in 4.14s** |
| Real three-circuit championship | Champion racer **3**; standings `(id, points, wins, position sum, best lap)` = `(3,65,2,5,20.03)`, `(0,61,1,5,20.03)`, `(1,45,0,9,20.03)`, `(2,39,0,11,29.58)` (times rounded for this report only) |
| Cross-method production result | Merge Sort, Quick Sort, Heap Sort, and `top_k(n)` outputs are exactly equal |
| Byte compilation | Exit code 0, no diagnostics |
| `pip check` | `No broken requirements found.` |
| Production source audit | No Pygame, `heapq`, `sorted()`, or `.sort()` matches in algorithms/models/engine/generation/tracks (`rg` exit 1 means no matches) |

The race engine now records authoritative completed-lap durations and each
racer's best lap in immutable snapshots. A racer with no completed valid lap
retains `None`, which compares as positive infinity without fabricating a time.

## Independent Stage 6 review — 19 November 2026

The review was limited to `AGENTS.md`, Sections 4.2, 4.6, 5.5, 6 and 9.1,
the Stage 6 models/engine/algorithms/tests, and the traceability/decision
records. No production code or test was changed during this review.

### Verified evidence

- Full regression: `.venv312\Scripts\python.exe -m pytest -q` — **113 passed
  in 5.49s**.
- An additional 200 seeded randomized trials (0–99 standings each) compared
  Merge Sort, Quick Sort, Heap Sort, and top-k for `k=0`, `n//2`, and `n`
  against a test-only built-in-sort oracle; every result agreed.
- Inspection verified that the three sorts and size-k heap receive the same
  `compare_championship_standings` function. Production code contains no
  `sorted()`, `.sort()`, or `heapq` substitution.
- The complete points table, final racer-ID tie-break, missing-fastest-lap
  infinity policy, comparison counters, stable Merge Sort, three-way Quick
  Sort, in-place working-array Heap Sort, and `O(n log k)` size-k heap design
  are implemented as documented.

### Review assumptions and interpretations

- **Verified specification fact:** race results are recorded after all racers
  finish or the time limit expires. An arbitrary in-progress snapshot is not a
  completed race result.
- **Verified implementation fact:** `next_checkpoint_index` is progress in the
  current lap, but remains at the completed checkpoint count while a racer is
  on the finish-to-start transfer and resets to zero on reaching Start.
- **Reviewer interpretation:** after a lap has been credited, its checkpoints
  must not be counted again when comparing two racers with the same completed-
  lap count. Whether the field is described as current-lap or cumulative
  progress, both racers have completed the same prior-lap checkpoints.
- **Approval assumption:** the Stage 6 prompt says to use an “approved
  documented” unfinished policy, but the immediately preceding register marked
  DEC-007 through DEC-009 and DEC-029 as approval-required. The implementation
  treated the prompt as approval; that inference is not an instructor rule.

### Findings

#### REV6-01 — High — between-lap racers receive stale checkpoint credit

- **Location:** `engine/championship.py::performances_from_snapshot`, around
  lines 91–113; `models/race.py::RacerSnapshot`; the reset in
  `engine/race.py::RaceEngine._arrive`, around lines 540–547.
- **Reproduction:** run Harbor with two laps and `time_limit=34.3`. All four
  racers are DNF with one completed lap. Racers 0, 1 and 3 have reached Start
  and expose `next_checkpoint_index=0`; racer 2 is still at Finish on the
  required return transfer and exposes `next_checkpoint_index=10`.
  `score_race(performances_from_snapshot(snapshot))` orders racer 2 first,
  producing `[2, 0, 1, 3]`.
- **Expected:** racer 2 must not be credited again for the ten checkpoints of
  the already-counted lap. With equal laps and no next-lap checkpoint progress,
  the documented elapsed-time/ID rules apply; racers already at Start must not
  rank behind the racer still returning from Finish.
- **Actual:** the adapter copies the stale `next_checkpoint_index` directly,
  and the snapshot omits `returning_to_start`, so scoring cannot normalize it.
- **Smallest correction:** expose current between-lap/return state (or an
  authoritative scoring checkpoint count) in `RacerSnapshot`; map return-leg
  progress to zero current-lap checkpoints, and add this exact deadline test.
- **Traceability impact:** R4-08, R9-06 and S6-01 are overstated.

#### REV6-02 — Medium — an incomplete snapshot is accepted as a race result

- **Location:** `engine/championship.py::Championship.record_snapshot`, around
  lines 190–195, and `performances_from_snapshot`.
- **Reproduction:** construct a Harbor `RaceEngine`, call `snapshot()` before
  advancing it, then call `Championship().record_snapshot(snapshot)`. The
  snapshot reports `complete=False`, but the championship records race 1 and
  awards all four racers zero points.
- **Expected:** snapshot integration must reject `complete=False`; Section 2.2
  permits scoring only after finish or time-limit termination.
- **Actual:** `record_snapshot` never checks `snapshot.complete`.
- **Smallest correction:** validate completion before conversion/mutation and
  add a rejection/atomicity test.
- **Regression risk:** three premature calls can make `champion()` available
  for a championship in which no race ran.

#### REV6-03 — Medium — race-result validation permits impossible timing data

- **Location:** `models/championship.py::RacePerformance.__post_init__`, around
  lines 35–53.
- **Reproduction:** `RacePerformance(0, "R", True, 2, 10, 10,
  finish_time=5, fastest_lap=9)` is accepted and receives 25 points, although a
  nine-second completed lap cannot fit inside a five-second race finish time.
- **Expected:** public boundary records reject internally inconsistent timing;
  at minimum, a supplied fastest lap cannot exceed a finished racer's finish
  time, and the intended relationship between elapsed and finish time must be
  explicit.
- **Actual:** each number is validated independently for sign/finiteness only.
- **Smallest correction:** add cross-field timing invariants appropriate to the
  documented result semantics and tests for impossible finished records.

#### REV6-04 — Medium — approval provenance for scoring defaults is uncertain

- **Location:** `docs/DECISIONS.md`, DEC-007 through DEC-009 and DEC-029;
  `engine/championship.py::score_race` and
  `compare_championship_standings`.
- **Verified fact:** before Stage 6 these choices were marked “approval
  required”; Stage 6 changed them to “approved by the prompt.” The prompt did
  not restate zero DNF points, `field size + 1`, zero bonuses, or infinity as
  explicit values.
- **Assumption:** “use the approved documented policy” may have been intended
  to approve the existing proposed rows, but that is not explicit evidence of
  which defaults the user/instructor accepted.
- **Expected:** project-selected scoring choices that can change the champion
  have explicit approval provenance and remain labeled as project rules.
- **Actual:** implementation and tests freeze the proposals while asserting
  approval by inference.
- **Smallest correction:** obtain one explicit confirmation of these four
  defaults; if confirmed, retain code and record the confirmation. Otherwise
  revise the policy and regenerate affected tests/results.

#### REV6-05 — Low — fastest-lap segment boundary is implemented but undocumented

- **Location:** `engine/race.py::RaceEngine._arrive`, around lines 540–555;
  `docs/DECISIONS.md`.
- **Reproduction:** the first lap timer starts at race time zero and ends at
  Finish. For later laps, `lap_start_time` resets only after the racer completes
  the Finish-to-Start transfer, so that transfer contributes to race finish
  time but to no lap time. Harbor racer 0 finishes in `54.31` seconds with a
  best lap of `20.03` seconds.
- **Expected:** because predefined Start and Finish vertices differ, document
  whether the mandatory transfer is excluded from lap timing or belongs to an
  adjacent lap before fastest-lap results are treated as authoritative.
- **Actual:** code consistently excludes it, but no decision row states that
  boundary.
- **Smallest correction:** add a decision describing the implemented timer
  start/end boundaries and one multi-lap timing assertion; no algorithm rewrite
  is needed if that policy is approved.

### Review conclusion

The manual algorithms, shared total comparator, points table, top-k ordering,
and normal three-race aggregation are correct for the tested inputs. Stage 6 is
not audit-clean because REV6-01 can produce an incorrect required unfinished
order and REV6-02 can turn uncompleted races into championship results.
REV6-03 is a public-boundary validation gap, REV6-04 requires explicit policy
confirmation, and REV6-05 is a documentation/test gap. No later-stage work was
started.

## Stage 6 audit resolution — 19 November 2026

All five Stage 6 review findings are resolved. The review above remains the
historical defect record; this section supersedes its former “not audit-clean”
conclusion.

| Finding | Resolution and regression evidence |
|---|---|
| REV6-01 | `RacerSnapshot` now exposes `returning_to_start`; snapshot adaptation assigns zero current-lap checkpoint credit during the between-lap transfer. At the Harbor `34.3`-second deadline all four one-lap racers now expose zero current-lap checkpoints and score in ID order `(0,1,2,3)`, not stale order `(2,0,1,3)`. |
| REV6-02 | `Championship.record_snapshot` rejects `complete=False` before conversion or mutation. The regression verifies the exception and `races_completed == 0`. |
| REV6-03 | `RacePerformance` now requires finished elapsed time to equal finish time, requires a completed lap before a fastest lap exists, and rejects fastest laps beyond the racer's elapsed/finish bound. |
| REV6-04 | The user's instruction to resolve every Stage 6 audit issue explicitly confirms DEC-007, DEC-008, DEC-009, and DEC-029 as project policies. The decision register records this provenance; they are not described as instructor rules. |
| REV6-05 | DEC-042 now states that timed laps run Start-to-Finish and exclude the required Finish-to-Start transfer. A two-lap regression proves total finish time `5.0` and fastest lap `2.0` for two 2-second outward laps separated by a 1-second transfer. |

### Post-fix verification

Executed with `.venv312\Scripts\python.exe` (Python 3.12.10):

| Check | Actual result |
|---|---|
| Focused championship/race suite | **40 passed in 4.20s** |
| Full regression suite | **117 passed in 5.18s** |
| Between-lap reproduction | Checkpoints `[(0,1,0),(1,1,0),(2,1,0),(3,1,0)]`; scored order `(0,1,2,3)` |
| Incomplete snapshot reproduction | Rejected with `cannot record an incomplete race snapshot`; championship remains at zero races |
| Byte compilation | Exit code 0, no diagnostics |
| `pip check` | `No broken requirements found.` |
| Production source audit | No Pygame, `heapq`, `sorted()`, or `.sort()` matches in algorithms/models/engine/generation/tracks (`rg` exit 1 means no matches) |

No Stage 7 experiments, UI, report, or packaging work was added.

## Stage 1 verification

Executed from the repository root using `.venv312`, created with the official
64-bit CPython 3.12 interpreter:

| Check | Command (abbreviated) | Actual result |
|---|---|---|
| Runtime/dependencies | `python -c "...importlib.metadata..."` | Python 3.12.10; pygame-ce 2.5.8; pytest 9.2.0; Matplotlib 3.11.2; PyInstaller 6.22.3 |
| Smoke/regression tests | `python -m pytest -q` | **9 passed in 2.82s** |
| Package imports | import all seven packages plus `main` | `imports: ok` |
| Byte compilation | `python -m compileall -q ...` | Exit code 0, no diagnostics |
| GUI launch/quit | `run_app(max_frames=3)` without dummy video | Pygame/SDL initialized with the `windows` display driver, rendered, and returned `gui_exit=0` |

The initial sandboxed dependency attempt failed because network sockets were
blocked; after explicit network approval and installation of the official
user-scoped Python 3.12 runtime, the project-local environment installation
completed successfully. This is recorded to avoid presenting the failed MSYS
source-build attempt as a success.

A window smoke check proves only initialization/render/quit, not gameplay or
algorithm correctness.

## Stage 2 verification

Executed with `.venv312\Scripts\python.exe` (Python 3.12.10):

| Check | Actual result |
|---|---|
| Focused graph/cost/search/routing suite | **22 passed in 0.33s** |
| Full regression suite | **31 passed in 0.55s** |
| `compileall` for algorithms/models/engine/tests | Exit code 0, no diagnostics |
| `pip check` | `No broken requirements found.` |
| Source dependency audit | No Pygame imports and no `heapq`, `sorted()`, or `list.sort()` use in Stage 2 production modules |

The independent weighted oracle exhaustively enumerates simple paths on a
small directed graph. It agrees with Dijkstra and A* at scalar cost 6. A
separate admissible-but-inconsistent heuristic case confirms A* reopens a
closed vertex and returns the optimal cost 3.5.

## Stage 3 verification

Executed with `.venv312\Scripts\python.exe` (Python 3.12.10):

| Check | Actual result |
|---|---|
| Focused selection/resource/cost/routing suite | **29 passed in 0.31s** |
| Full regression suite | **52 passed in 0.67s** |
| `compileall` for algorithms/models/engine/tests | Exit code 0, no diagnostics |
| `pip check` | `No broken requirements found.` |
| Source dependency audit | No Pygame imports and no `heapq`, `sorted()`, or `list.sort()` use in Stage 3 production modules |

The DP suite compares against independent exhaustive subset enumeration on
small inputs. Required outcomes are: supplied case greedy 30 vs DP 48; team
case 1 greedy 20 vs DP 28; team case 2 greedy 30 vs DP 46. Route-resource tests
also verify a four-second nitro window spanning two edges uses 33 fuel and 11
seconds, including a partial second-edge effect.

## Stage 4 verification

Executed with `.venv312\Scripts\python.exe` (Python 3.12.10):

| Check | Actual result |
|---|---|
| Focused event/MST/backtracking/circuit suite | **15 passed in 1.15s** |
| Full regression suite | **67 passed in 1.21s** |
| Independent MST oracle | Kruskal cost **4**, matching exhaustive spanning-tree enumeration |
| Circuit validation | **3/3 valid**: Harbor Loop, Desert Switchbacks, Forest Ring |
| Package/import-order checks | Both `generation`/`data.tracks` import orders pass; all three circuits load fresh |
| `compileall` for production packages/data/tests | Exit code 0, no diagnostics |
| `pip check` | `No broken requirements found.` |
| Source dependency audit | No Pygame, `heapq`, `sorted()`, or `list.sort()` use in Stage 4 production modules |

The event suite exercises the exact priority map, triple-key ties, lazy
cancellation storage, all-six same-time processing, explicit restoration,
invalid targets/states, and independent oil/speed overlap expiry. The circuit
suite also proves deterministic reconstruction and explicit invalid-candidate
rejection.

## Pending by design

- Experiments, report, packaging, and final deliverables belong to later
  explicitly requested stages.
- Real-display Stage 7 usability remains unverified until
  `docs/MANUAL_PLAYTEST.md` is executed; dummy-driver behavior is covered.
- The polished user-facing automatic circuit generator remains an unselected
  Section 8 bonus. Mandatory MST and backtracking already have real roles in
  constructing the three predefined circuits.
- The recommended refuelling DP extension was not selected; mandatory DP is
  fulfilled by the integrated 0/1 Knapsack implementation.
- Real circuit-specific normalization references and numeric cost choices must
  be frozen before experiments; Stage 2 uses the documented defaults.
- Route results and exact optimized metrics are integrated into the visual
  planner; circuit-specific numeric tuning still belongs before experiments.

## Blockers

- All independent Stage 4 through Stage 7 review findings are corrected and
  regression-tested; real-display checklist execution is the remaining Stage 7
  verification activity, not a claimed pass.
- Later stages remain gated on a new prompt and the remaining approval-required
  choices in `docs/DECISIONS.md`.

## Independent Stage 4 review — 18 November 2026

Review scope was limited to Sections 3, 4.1, 4.5, 5.4, 6, 8, and 9.1,
`AGENTS.md`, Stage 4 production/tests, the decision and architecture records,
and the traceability matrix. No later-stage feature was implemented and no
production module was changed during this review.

### Verified evidence

- Full regression: `.venv312\Scripts\python.exe -m pytest -q` — **67 passed in
  1.88s**.
- Focused Stage 4 suite: `python -m pytest tests/test_events.py
  tests/test_generation.py -q` — **15 passed in 0.98s**.
- A seeded independent reference check compared 100 random custom-heap cases
  with Python's `heapq`; all extraction orders matched. `heapq` was used only
  by the audit command, not production code.
- An independent exhaustive spanning-tree oracle checked 150 random graphs
  with 2–6 vertices. Every connected Kruskal result had the oracle minimum
  weight, and every graph without a spanning tree returned `connected=False`.
- Manual inspection verified shared implementations: circuit construction calls
  `kruskal_mst` and `place_roles_with_retries`; validation calls the production
  DFS, Dijkstra/checkpoint planner, resource simulation, and event validation.
- Seeds, heap keys, road-ID MST ties, graph iteration, and predefined templates
  provide deterministic outputs for the tested paths. All three shipped
  circuits contain four positive obstacle penalties and currently validate.

### Review assumptions and interpretations

- **Verified specification fact:** Section 5.4 says the construction pipeline
  validates and retries to a documented limit, and separately names obstacle
  placement as a backtracking role.
- **Project-model interpretation:** REV4-03 treats positive
  `Edge.obstacle_penalty` as the current obstacle representation because that is
  the representation used by the cost model and shipped circuits. If oil-spill
  events are intended to satisfy the static obstacle requirement instead, that
  interpretation must be documented and tested.
- **Senior-review expectation, not an instructor rule:** REV4-04 applies the
  normal atomic-validation contract that a failed public scheduling call should
  not consume an ID or leave queue storage. The source specification requires
  validation but does not explicitly state failure atomicity.
- **Unspecified policy:** Section 4.5 requires current-state validity but does
  not define whether redundant/idempotent toggles are valid. REV4-08 therefore
  reports a policy/test gap rather than asserting which transition rule is
  correct.

### Findings

#### REV4-01 — High — invalid road-event target crashes validation

- **Location:** `generation/validator.py::validate_circuit`, event-validation
  and closure loop around lines 128–158, especially `graph.edge(event.target_id)`
  at line 141.
- **Reproduction:** clone Harbor Loop, replace its road-blockage target with
  edge ID `9999`, and call `validate_circuit`. Actual result is `KeyError:
  'unknown edge id 9999'`.
- **Expected:** an invalid candidate must return `valid=False` with an actionable
  event-target error; validation must not raise for data it is responsible for
  rejecting.
- **Actual:** the first event-validation loop records the invalid target, but a
  later closure-simulation loop dereferences the same target without a guard.
- **Smallest correction:** retain which road events passed target validation
  and simulate closures only for those events; guard restoration with
  `try/finally`. Add a validator-level missing-road-target regression test.
- **Traceability impact:** R5-22 and the validator portion of R4-24 are not fully
  implemented despite their current status/wording.

#### REV4-02 — Medium — validation rejection is not retried

- **Location:** `generation/builder.py::build_predefined_circuit`, lines
  194–243.
- **Reproduction:** mock `generation.validator.validate_circuit` to reject a
  candidate, call `build_predefined_circuit(..., max_retries=3)`, and inspect
  the mock. Actual validator call count is **1**, followed immediately by
  `CircuitBuildError`.
- **Expected:** Section 5.4's pipeline says to validate and retry up to the
  documented limit. `max_retries=3` should permit up to three deterministic
  candidate/placement attempts when validation rejects a candidate.
- **Actual:** retries apply only inside role placement. Once placement succeeds,
  a validator rejection terminates construction.
- **Smallest correction:** make one deterministic placement/materialization/
  validation attempt per derived seed and continue after validation failure;
  report all-attempt failure after the limit. Avoid nesting two independent
  100-attempt loops. Test a forced first rejection followed by acceptance.
- **Traceability impact:** R5-20 and DEC-024 overstate the completed pipeline.

#### REV4-03 — Medium — obstacle-free circuits pass the validator

- **Location:** `generation/validator.py::validate_circuit`, lines 29–166.
- **Reproduction:** clone Harbor Loop while replacing every edge's
  `obstacle_penalty` with `0.0`; retain its otherwise valid topology/events.
  Actual result is `CircuitValidationReport(valid=True, errors=())`.
- **Expected:** Section 4.1 requires obstacles and closures; the shared
  validator should reject a circuit missing the modeled obstacle feature.
- **Actual:** difficulty levels and closure events are checked, but positive
  obstacle presence is not.
- **Smallest correction:** add an explicit obstacle invariant, such as at least
  one edge with positive base obstacle penalty, or document and test a different
  authoritative obstacle representation. Add a rejection test.
- **Traceability impact:** R4-01's claimed topology validation is incomplete.

#### REV4-04 — Medium — failed event scheduling mutates queue state

- **Location:** `engine/events.py::EventEngine.schedule`, lines 162–187.
- **Reproduction:** schedule event ID `7` against missing edge `99`; the call
  raises the expected `ValueError`. Scheduling valid event ID `7` afterward
  raises `ValueError: duplicate event id 7`; queue storage is `1` and
  `has_known_id(7)` is true.
- **Expected:** boundary validation failure should be atomic: no queued entry,
  no consumed ID, and a corrected event with that ID should be accepted.
- **Actual:** the event is inserted first, then validation failure lazily
  cancels it while permanently retaining the known ID.
- **Smallest correction:** construct the event using `queue.next_sequence`,
  validate it, then call `queue.insert`; add an atomic-failure regression test.

#### REV4-05 — Medium — backtracking does not place obstacles

- **Location:** `generation/builder.py::_placement_requests` and
  `_edge_from_endpoints`, lines 42–68 and 100–127.
- **Reproduction:** inspect placement requests/assignments: they contain ten
  checkpoints, fuel stations, nitro pickups, and one dead end, but no obstacle
  role. Obstacles are assigned independently by `edge_id % 7 == 0`.
- **Expected:** Section 5.4 explicitly assigns backtracking a role in placing
  checkpoints, services, **and obstacles** under documented constraints.
- **Actual:** backtracking has real checkpoint/service/dead-end work, but
  obstacle placement is not constraint-based and has no obstacle-spacing or
  bridge-safety pruning rule.
- **Smallest correction:** represent obstacle placement requests/constraints
  explicitly and materialize their selected edges/vertices, or extend the
  backtracking model with a small edge-role placement phase. Test spacing and
  critical-backbone safety.
- **Traceability impact:** R5-18/R5-20 are only partial for obstacle placement.

#### REV4-06 — Low — node exploration can exceed its declared bound

- **Location:** `generation/backtracking.py::place_roles.search`, lines 139–156.
- **Reproduction:** one impossible request with two candidates and
  `max_nodes=1` returns `explored_nodes=2` and `failure_reason='node limit
  reached'`.
- **Expected:** explored nodes must be at most the configured hard limit.
- **Actual:** the code increments first and tests `explored > max_nodes`, so it
  counts one candidate beyond the limit.
- **Smallest correction:** check `explored >= max_nodes` immediately before
  incrementing/trying each candidate. Add an exact-bound assertion.

#### REV4-07 — Low — backtracking auxiliary-space complexity is understated

- **Location:** `docs/ARCHITECTURE.md`, Stage 4 complexity table line 187.
- **Reproduction:** each of `r` requests can contain up to `V` allowed IDs and
  `place_roles` copies every domain into a shuffled list.
- **Expected:** document auxiliary space as `O(D + r + V)`, where `D` is the
  total domain size and may be `O(rV)`, plus graph storage.
- **Actual:** the table states `O(r+V)` and omits copied domains.
- **Smallest correction:** update the complexity row; no production change is
  required.

#### REV4-08 — Low — “current-state validity” is not defined or tested

- **Location:** `engine/events.py::_validate_event`,
  `tests/test_events.py::test_invalid_event_targets_and_states_are_rejected`,
  and traceability row R4-24.
- **Reproduction:** the named test checks missing/wrong targets and missing
  parameters, but no already-open shortcut, already-disabled station, redundant
  clear, or collected nitro state. `_validate_event` likewise has no transition
  policy beyond target/type/parameter shape.
- **Expected:** either define idempotent state changes as valid, or reject and
  test transitions the project considers invalid, as required by Section 4.5.
- **Actual:** the traceability wording claims invalid-state coverage without a
  documented state-validity rule.
- **Smallest correction:** document the idempotency/current-state policy in
  `docs/DECISIONS.md`, implement only the chosen invalid transitions, and add
  explicit state-transition tests.

### Review conclusion

No critical defect was found. The heap, Kruskal implementation, deterministic
ordering, overlap aggregation, shipped-circuit happy paths, and existing
regression suite are sound under tested inputs. Stage 4 is **not audit-clean**:
REV4-01 is a direct validator correctness failure, while REV4-02 through
REV4-05 are material requirement/coverage gaps. REV4-06 through REV4-08 are
smaller boundedness, complexity-documentation, and test-policy issues.

## Stage 4 audit resolution — 19 November 2026

All review findings above are resolved without starting a later stage:

| Finding | Resolution and regression evidence |
|---|---|
| REV4-01 | Validator now closure-tests only events that passed target validation and always restores edge status with `try/finally`; a missing road target returns `valid=False` instead of raising. |
| REV4-02 | The builder now retries the complete placement/materialization/validation candidate using deterministic derived seeds; a forced first rejection succeeds on attempt 2. |
| REV4-03 | Validator now requires at least one positive modeled obstacle; an obstacle-free clone is rejected. |
| REV4-04 | `EventEngine.schedule` constructs and validates before queue insertion; failed calls leave no storage/known ID and the ID can be reused. |
| REV4-05 | Backtracking now selects an explicit obstacle anchor, materialized only on a non-MST, non-shortcut road; all shipped circuits use the role. |
| REV4-06 | Candidate exploration checks the hard node limit before incrementing; `max_nodes=1` reports exactly one explored node. |
| REV4-07 | Architecture now states `O(D+r+V)` auxiliary space, with total domain size `D` up to `O(rV)`. |
| REV4-08 | DEC-038 defines redundant transitions as deterministic idempotent no-ops, and explicit shortcut/station/nitro/road-clear tests cover the policy. |

Post-correction verification with `.venv312\Scripts\python.exe`:

| Check | Actual result |
|---|---|
| Focused Stage 4 suite | **22 passed in 3.13s** |
| Full regression suite | **74 passed in 4.19s** |
| Circuit validation | **3/3 valid**; obstacle edges Harbor `106`, Desert `106`, Forest `107`, all outside their MST backbones |
| Byte compilation | Exit code 0, no diagnostics |

## Stage 5 verification — 19 November 2026

Executed with `.venv312\Scripts\python.exe` (Python 3.12.10):

| Check | Actual result |
|---|---|
| Focused headless race suite | **12 passed in 1.51s** |
| Full regression suite | **86 passed in 3.25s** |
| Standard Harbor headless demonstration | Complete; finish order `(0, 1, 3, 2)`; all four racers finished two laps without DNF |
| Three-lap circuit coverage | Harbor Loop, Desert Switchbacks, and Forest Ring each completed with all four racers finishing three laps |
| Frame-rate independence | One 180-second frame equals repeated 0.3-second frames exactly at the immutable snapshot level |
| Opponent policies | Fixed balanced route, designated-shortcut/fallback, and minimum-distance divergence all asserted independently |
| Required integration edges | Ordered checkpoint skip, same-time command/closure, mid-edge closure, wait/recover, refuel, partial-edge/waiting nitro expiry, fuel DNF all pass |
| Byte compilation | Exit code 0, no diagnostics |
| `pip check` | `No broken requirements found.` |
| Source dependency audit | No Pygame, `heapq`, `sorted()`, or `list.sort()` use in production algorithm/model/engine/generation/track modules |

The headless demonstration is evidence for simulation behavior only. Stage 5
does not claim final Pygame screens, championship standings/scoring, or packaged
executable behavior.

## Independent Stage 5 review — 19 November 2026

The review was limited to `AGENTS.md`, Sections 2.2–2.3, 4.1–4.5 and 9.1,
Stage 5 code/tests, approved race decisions, architecture, and traceability.
No production code or test was changed during this review.

### Verified evidence

- Full regression: `.venv312\Scripts\python.exe -m pytest -q` — **86 passed in
  2.82s**.
- The standard Harbor snapshot was reproduced exactly with frame chunks of
  `0.07`, `0.13`, `0.30`, and `0.91` seconds: tick **956**, finish order
  `(0, 1, 3, 2)`. Frame partitioning is deterministic for the tested inputs.
- Manual inspection verified that gameplay calls the shared `EventEngine`,
  checkpoint policy, Dijkstra/checkpoint planner, `ResourceRules`, edge
  traversal, refuel, and pickup implementations. No parallel physics or route
  algorithm was introduced.
- Existing tests positively cover four racers, all three predefined circuits,
  two/three laps, checkpoint skipping, directed shortcuts, aligned simultaneous
  events, mid-edge closure, nitro, refuelling, finish ties, and explicit DNF.

### Review assumptions and interpretations

- **Verified specification fact:** a racer lacking fuel is DNF only when no
  permitted refuelling/recovery option exists; every opponent must obey fuel
  constraints, and opponent 3's selected station must be reachable.
- **Project-decision fact:** DEC-011 says waiting is for queued events that may
  restore connectivity, not any unrelated event in the queue.
- **Reviewer interpretation:** the configurable race time limit is a hard
  simulation deadline. Finishing after it cannot count merely because the
  deadline fell inside a fixed tick. This follows the documented purpose of a
  time limit but the source specification does not define tick quantization.
- **Reviewer interpretation:** “until collected or about 25 seconds” means
  collecting an event-activated nitro pickup must terminate that activation.
  Whether a permanently active base pickup should respawn requires an explicit
  project policy; current behavior is undocumented.
- **Verified specification fact:** opponent 1 calls for a stored main route and
  documented fixed detour. A newly computed shortest/checkpoint route is
  deterministic, but it is not a fixed stored detour.

### Findings

#### REV5-01 — High — events inside a fixed tick occur after later motion

- **Location:** `engine/race.py::RaceEngine._step` and `_advance_racer`, around
  lines 161–315.
- **Reproduction:** use `fixed_dt=1.0`; edge 0 reaches an intersection at
  `t=0.5`; schedule edge 1 to block at `t=0.5`. After one tick, all racers have
  already traversed edge 1, reached the finish, and started the return edge;
  edge 1 is still Open. The event is first applied during the next tick at
  simulation time `1.0`.
- **Expected:** at `t=0.5`, apply the complete event batch before any racer
  arriving at that same timestamp selects/enters edge 1.
- **Actual:** commands/events are checked only at tick start, while motion can
  cross multiple arrival and edge-entry timestamps within the full tick.
- **Smallest correction:** subdivide each fixed tick at the earliest pending
  command/event/deadline/racer-arrival timestamp. At each boundary, apply the
  documented same-time order before continuing the remaining tick duration.
  Add a non-grid-aligned event/arrival regression.
- **Traceability impact:** S5-01 and DEC-039 overstate exact same-time ordering.

#### REV5-02 — High — racers can finish after the configured deadline

- **Location:** `engine/race.py::RaceEngine._step`, especially the time-limit
  check around lines 161–177.
- **Reproduction:** two directed lap edges take `0.25` and `0.10` seconds;
  configure two laps, `fixed_dt=1.0`, and `time_limit=0.5`. All racers are
  recorded as finishers at `0.6`, and finish order is `(0, 1, 2, 3)` even
  though the deadline was `0.5`.
- **Expected:** advance only to `0.5`, then mark still-active racers unfinished/
  DNF according to the documented policy.
- **Actual:** the engine advances the entire one-second tick and exempts racers
  that finish after the deadline from the post-tick DNF pass.
- **Smallest correction:** include the deadline as a tick subdivision boundary,
  process motion only up to it, and terminate active racers before later
  arrivals. Add exact-before/at/after-deadline tests.
- **Traceability impact:** DEC-006 and the implemented portion of R4-08 are not
  correct for non-grid-aligned limits.

#### REV5-03 — High — human is DNF at an available fuel station

- **Location:** `engine/race.py::RaceEngine._enter_next_edge`, around lines
  368–390.
- **Reproduction:** on the station test circuit, give the human `1.5` fuel.
  After spending `1.0` to reach the active station, the next edge requires
  `1.0`. Actual state is immediate DNF with `0.5` fuel and reason
  `insufficient fuel for next edge`, although the station is active and a
  purchase is legal.
- **Expected:** stop at the station in a visible waiting-for-resource state so
  the human can submit `REFUEL`; DNF is permitted only if refuelling/recovery is
  unavailable.
- **Actual:** every insufficient-fuel edge entry calls `_mark_dnf` without
  checking an available station or recovery command.
- **Smallest correction:** before DNF, check current active station/tank
  headroom. Opponents may auto-refuel; the human should remain stopped for a
  command, bounded by the race limit. Add this exact scenario.
- **Traceability impact:** R4-06 and the identical-recovery part of R4-18 are
  not fully implemented.

#### REV5-04 — Medium — opponent station selection ignores fuel feasibility

- **Location:** `engine/opponents.py::_refuel_route`, lines 64–94, plus the
  fixed-main fast path in `engine/race.py::_choose_route`, lines 316–346.
- **Reproduction:** from the start, station 1 is distance `1` but its first edge
  costs `30` fuel; station 2 is distance `10` with an edge costing `1`; racers
  have `20` fuel. Shortcut-first and minimum-distance opponents select station
  1 and immediately DNF even though station 2 is fuel-feasible. The fixed-main
  opponent bypasses `_refuel_route` at the lap start and follows its stored
  route instead.
- **Expected:** “eligible/reachable” station selection must obey current fuel;
  opponent 3 chooses the nearest fuel-feasible station on its route, while
  opponents 1/2 use their documented first eligible station rule.
- **Actual:** Dijkstra checks graph reachability only; candidate paths are not
  resource-simulated, and fixed-main selection can run before refuel planning.
- **Smallest correction:** resource-simulate each candidate path with current
  fuel, reject infeasible candidates, and apply below-25% station policy before
  the fixed-main shortcut. Add multiple-station tests distinguishing the three
  policies.
- **Traceability impact:** R4-15 through R4-18 claim more coverage than the
  current single-station test proves.

#### REV5-05 — Medium — recovery waits for unrelated events

- **Location:** `engine/race.py::RaceEngine._advance_racer`, the
  `len(self.event_engine.queue) > 0` check around line 297.
- **Reproduction:** use a graph with no start-to-finish route and schedule only
  an unrelated nitro-pickup event at `t=10` with expiry at `t=11`. At `t=0.1`
  the racer is waiting rather than DNF; it becomes DNF only at `t=11` after the
  unrelated event and expiry leave the queue.
- **Expected:** wait only when a known pending edge/shortcut expiry or change
  can restore a required route; otherwise DNF immediately.
- **Actual:** any queued event, including an unrelated service event, is treated
  as a possible connectivity recovery.
- **Smallest correction:** expose/query pending edge-status recovery events for
  the blocked cut/required route, or conservatively restrict waiting to pending
  road/shortcut events. Add unrelated-service versus relevant-reopen tests.
- **Traceability impact:** DEC-011 and R5-22's no-silent-freeze recovery claim
  are only partially implemented.

#### REV5-06 — Medium — collected nitro pickup can reactivate on expiry

- **Location:** `engine/race.py::RaceEngine._arrive` around line 425 and
  `engine/events.py::EventEngine._recompute_service` around lines 352–361.
- **Reproduction:** start with an active nitro pickup; apply an idempotent
  temporary booster event at `t=0`; collect the pickup at about `t=1` (it
  becomes inactive); when the event expires at `t=2`, the vertex becomes active
  again because the event engine restores its captured base state.
- **Expected:** under the “until collected” interpretation, collection ends the
  active booster and expiry must not resurrect it without a new activation.
- **Actual:** race collection mutates the graph directly but does not update or
  cancel the event engine's active/base service state.
- **Smallest correction:** add an authoritative service-consumption operation
  to `EventEngine` that removes/cancels the pickup effect and establishes the
  post-collection state. Document whether base pickups respawn. Add collection-
  before-expiry and overlapping-activation tests.
- **Traceability impact:** R4-20's “until collected” integration is untested.

#### REV5-07 — Medium — opponent 1 has no stored fixed detour

- **Location:** `engine/race.py::RaceEngine.__init__` and `_choose_route`, around
  lines 32–90 and 316–346; `models/circuit.py::Circuit`.
- **Reproduction:** a Harbor engine has `_fixed_main_route` and
  `_fixed_return_route`, but no fixed-detour record; when the fixed route is
  illegal, `_choose_route` falls through to `plan_opponent_route`, which
  computes a fresh checkpoint-aware route from live graph state.
- **Expected:** Section 4.4 requires a stored main route and documented fixed
  detour, with wait/recovery when that detour is unavailable.
- **Actual:** the main/return route is stored only on the race instance, and the
  blockage response is dynamic rerouting rather than a fixed detour.
- **Smallest correction:** add validated opponent route metadata to `Circuit`
  (main, designated shortcut, and fixed detour or per-blockage detours), consume
  it in opponent 1, and test unavailable-detour waiting.
- **Traceability impact:** R4-15 and DEC-028 should be Partial until corrected.

#### REV5-08 — Low — movement-tick complexity is understated

- **Location:** `docs/ARCHITECTURE.md`, Stage 5 complexity paragraph around
  line 222.
- **Reproduction:** with a large fixed step, `_advance_racer` can traverse many
  edges, resolve multiple arrivals, and invoke route searches within one tick.
  The deadline reproduction crosses five edge/arrival transitions per racer in
  one tick.
- **Expected:** state movement-only cost as `O(RK)` for up to `K` edge/stop/
  arrival transitions in a tick, plus any route searches; `K` is not always 1.
- **Actual:** documentation states a normal movement-only tick is `O(R)`.
- **Smallest correction:** update the complexity statement; no production
  change is required.

### Review conclusion

No nondeterminism or shared-implementation duplication was found in the tested
happy paths, and all 86 existing tests pass. Stage 5 is nevertheless **not
audit-clean**. REV5-01 and REV5-02 affect simulation-time correctness;
REV5-03 violates the explicit fuel/DNF rule. REV5-04 through REV5-07 are
material opponent/recovery/service requirement gaps, while REV5-08 is a
documentation error. Existing tests use aligned event/deadline times and one
station, so they do not expose these failures.

## Stage 5 audit resolution — 19 November 2026

All eight independent-review findings are resolved within Stage 5 scope.
The review above remains as the historical defect record; this section records
the corrections and supersedes its former “not audit-clean” conclusion.

| Finding | Resolution and regression evidence |
|---|---|
| REV5-01 | The fixed-step scheduler now subdivides at commands, event times, stop completions, arrivals, and deadlines. A `fixed_dt=1.0` regression proves a blockage at `t=0.5` is applied before racers arriving at `t=0.5` can enter the blocked edge. |
| REV5-02 | The time limit is an exact boundary; same-time arrivals resolve and remaining racers become DNF before later motion. A non-grid deadline test ends exactly at `t=0.5` with no late finish. |
| REV5-03 | A human without enough fuel at an active station waits for a `REFUEL` command instead of becoming DNF; the command resumes the normal fixed-stop flow. |
| REV5-04 | Every candidate station route is resource-simulated with current fuel. The below-25% policy runs before the fixed-route fast path. Tests cover an attractive infeasible station and distinguish first-eligible from minimum-distance station selection. |
| REV5-05 | Waiting now requires a queued road/shortcut event capable of restoring connectivity; an unrelated future penalty event produces immediate explicit DNF. |
| REV5-06 | Nitro pickup collection is committed through `EventEngine`, removes active booster effects, and changes base service state. An old expiry no longer resurrects a collected pickup. |
| REV5-07 | `Circuit` now stores validated main, return, fixed-detour, and designated-shortcut metadata. Opponent 1 consumes only its stored applicable route and the shipped blocked-return scenario selects the stored detour. |
| REV5-08 | Architecture complexity now states `O(RK)` boundary/movement work per fixed tick, before route searches. |

### Post-fix verification

Executed with `.venv312\Scripts\python.exe` (Python 3.12):

| Check | Actual result |
|---|---|
| Focused race suite after final regression addition | **19 passed in 2.93s** |
| Final full regression suite | **96 passed in 2.95s** |
| Three predefined two-lap headless races | All complete; all four racers finished without DNF. Finish orders: Harbor `(0, 1, 3, 2)`, Desert `(3, 0, 2, 1)`, Forest `(3, 0, 1, 2)` |
| Byte compilation | Exit code 0, no diagnostics |
| `pip check` | `No broken requirements found.` |
| Production dependency audit | No Pygame, `heapq`, `sorted()`, or `.sort()` match in algorithms/models/engine/generation/tracks (`rg` exit 1 means no matches) |

No later-stage UI, scoring, sorting, experiments, or packaging work was added.

## Independent Stage 7 review — 20 November 2026

The review was limited to `AGENTS.md`, the relevant portions of Sections 2–5
and 9.1, current UI/Lab deliverables, authoritative engine/algorithm interfaces,
and the traceability matrix. No Stage 7 production code or tests were changed
during this review.

### Verified evidence

- Full regression: `.venv312\Scripts\python.exe -m pytest -q` — **117 passed
  in 6.56s**. This is the same test count as before the Stage 7 UI work; no
  committed Stage 7 screen/navigation test exists.
- With SDL's dummy driver, all five registered screens constructed and drew at
  1280×720 without an exception: Main Menu, Track Explorer, Racing, Algorithm
  Lab, and Championship Dashboard.
- A headless manager-driven Quick Race completed in 383 updates of 0.25 seconds
  (simulation time `95.56588566832652`), recorded one result, produced finish
  order `(0,1,3,2)`, and displayed racer 0 as the one-race champion.
- The Lab exposes 12 entries in six logical groups. All entries executed; BFS's
  registered implementation is exactly `algorithms.bfs.bfs`, and inspection
  verified the other entries similarly invoke production algorithm/classes.
- Fixed-step simulation remains in `RaceEngine`; rendering passes frame time to
  its accumulator rather than owning physics. Lab playback caps a frame update
  at eight trace steps, graph traces at 240 records, and backtracking at 200
  nodes, so no unbounded loop was found in the UI path.
- **Not verified:** visual usability on a real display and a complete manual
  mouse/keyboard play-through. Only dummy-driver rendering was exercised, so
  this review does not claim visual usability.

### Review assumptions and interpretations

- **Verified specification fact:** the Track Explorer must display alternative
  paths, not merely compute/count them; the Dashboard must show race results as
  well as aggregate standings; and Stage 7 explicitly requests automated
  screen/navigation tests plus a manual play-test checklist.
- **Reviewer interpretation:** a route-choice command is “usable” only if the
  player can see which numbered input selects which outgoing edge/destination.
  Automatic routing proves completion but does not make an undisclosed numeric
  mapping a meaningful strategic control.
- **Reviewer interpretation:** Lab frames reconstructed solely from a completed
  result are output presentation, not intermediate algorithm state. Adding
  optional observers to production implementations preserves the same-code
  requirement; reimplementing the algorithm in UI code would not.
- **Ambiguity:** Section 2.1 says Main Menu should expose
  “instructions/settings.” It is unclear whether a static instruction line is
  sufficient or whether configurable settings are mandatory; REV7-08 is
  therefore low severity.

### Findings

#### REV7-01 — High — required UI/navigation tests and manual checklist are absent

- **Location:** `tests/` (no Stage 7 UI test module); `docs/` (only the four
  tracking documents, no manual play-test checklist); `tests/test_smoke.py`.
- **Reproduction:** `rg --files tests docs` shows no UI navigation/play-test
  artifact. The full suite remains **117 tests**, and the only application test
  launches one Main Menu frame and quits.
- **Expected:** automated reachability/navigation checks for all five screens,
  planner/race/Lab/dashboard interactions, clean exit, and a manual checklist
  covering actual display, keyboard, mouse, full race, events, Lab controls,
  and championship flow.
- **Actual:** no committed test drives screen transitions or asserts rendered
  Stage 7 state, and no checklist exists.
- **Smallest correction:** add focused dummy-driver screen/navigation tests and
  `docs/MANUAL_PLAYTEST.md`; execute the checklist on a real display and record
  unverified items honestly.
- **Traceability impact:** R2-01 through R2-05 and Stage 7 acceptance lack the
  required evidence.

#### REV7-02 — High — several Lab families do not expose intermediate algorithm state

- **Location:** `ui/lab.py::AlgorithmLabController._selection_run`,
  `_run_backtracking`, `_run_mst`, and `_sort_run`, around lines 214–323.
- **Reproduction:** select DP, Greedy, Backtracking, Merge Sort, Quick Sort, or
  Heap Sort. Each production function runs to completion synchronously; the Lab
  then manufactures frames from selected items, final assignments, or the
  final sorted ranking. For example, sorting frames reveal final ranks one by
  one but never show partitions, merges, heap construction, or swaps.
- **Expected:** step/pause/resume must expose recorded or live intermediate
  state and counters from the same production implementation for each assessed
  family represented in the Lab.
- **Actual:** BFS/DFS/Dijkstra/A* have real `TraceCollector` steps, while several
  other families provide result-derived presentation only. Playback controls
  animate those strings, not the algorithm's execution states.
- **Smallest correction:** add optional bounded trace/observer hooks to the
  existing DP, greedy, backtracking, MST, heap, and sorting implementations and
  have the Lab replay those records. Keep the no-trace gameplay path unchanged;
  do not copy algorithm logic into `ui/`.
- **Traceability impact:** R1-12 and R2-04 are only partially satisfied.

#### REV7-03 — Medium — Track Explorer counts alternatives but does not display them

- **Location:** `ui/screens.py::TrackExplorerScreen.draw`, around lines
  252–294.
- **Reproduction:** open Harbor in Track Explorer. DFS computes
  `alternative_paths`, but the side panel displays only
  `alternatives=<count>` and the graph highlights only
  `self.dijkstra_result.edge_ids`.
- **Expected:** actual alternative route vertex/edge sequences must be visible
  or selectable and distinguishable from the optimized route.
- **Actual:** no alternative path sequence or overlay is rendered.
- **Smallest correction:** add a bounded previous/next alternative selector,
  show its vertex sequence and metrics, and draw it with a distinct legend/color.

#### REV7-04 — Medium — numeric route commands have no visible edge mapping

- **Location:** `ui/screens.py::RacingScreen._choose_edge`, around lines
  340–358, and `RacingScreen.draw`.
- **Reproduction:** at a vertex press `1`–`9`. The command indexes the tuple from
  `graph.neighbors(current_vertex_id)`, but the Racing Screen displays neither
  numbered outgoing choices nor edge IDs/destinations; graph roads are also
  unlabeled.
- **Expected:** a player can make an informed keyboard/mouse route choice with
  destination, legality/status, and preferably route cost visible.
- **Actual:** the mapping is undisclosed. Auto-route allows the race to finish,
  but manual route choice is guesswork.
- **Smallest correction:** render a numbered/clickable outgoing-edge list at
  each player vertex, including destination, shortcut/status and effective
  metrics, using the same neighbor tuple consumed by `_choose_edge`.

#### REV7-05 — Medium — oil-spill state is not visually identifiable

- **Location:** `ui/rendering.py::draw_graph`, edge-color selection around
  lines 87–103; `ui/screens.py::RacingScreen.draw`, event/status feedback around
  lines 408–416.
- **Reproduction:** advance Harbor past `t=15`. Edge 3 has
  `difficulty_modifier=2`, no speed cap, and status Open. The renderer gives it
  the ordinary-road color; the side status list checks only Restricted or a
  non-null speed cap. Event feedback says only `IDs (2,3,5)`.
- **Expected:** dynamic road conditions, including the oil penalty, have a
  visible state/legend or descriptive event feedback.
- **Actual:** the oil-affected edge is visually indistinguishable from a normal
  open road, and numeric event IDs do not identify the effect.
- **Smallest correction:** render `difficulty_modifier > 0` distinctly and map
  event IDs to type/target descriptions in the feedback panel.

#### REV7-06 — Medium — Dashboard omits individual race results/history

- **Location:** `ui/screens.py::ChampionshipDashboardScreen.draw`, around lines
  562–599.
- **Reproduction:** complete one or more races and open the Dashboard. It shows
  aggregate points, wins, position sum, best lap, and races entered, but never
  reads `Championship.race_history` or shows finish position/time, DNF, or
  points awarded for an individual race.
- **Expected:** accessible race results plus standings/statistics/top-k and the
  champion.
- **Actual:** aggregate standings/top-k/sorts/champion are present; per-race
  results are absent.
- **Smallest correction:** add a bounded race selector/history panel backed by
  `race_history`, showing each `RaceAward` position, finish/DNF state, time,
  fastest lap, and points.

#### REV7-07 — Medium — Stage tracking and run documentation still describe the UI as absent

- **Location:** `README.md` introduction; `docs/REQUIREMENTS.md` rows R1-12 and
  R2-01 through R2-05; `docs/PROGRESS.md` current stage/pending statements.
- **Reproduction:** search for the five screen requirement rows. They remain
  `Planned`, while README states the five-screen GUI is intentionally not
  implemented and progress still says no Stage 7 UI work was added.
- **Expected:** current delivery status, code/test mapping, limitations and
  actual verification are recorded after the stage.
- **Actual:** documentation contradicts the repository contents and provides no
  Stage 7 verification record.
- **Smallest correction:** after functional gaps/tests are addressed, update
  README and all three tracking documents with accurate Partial/Implemented
  status, mappings, evidence, and the manual-test limitation.

#### REV7-08 — Low — Main Menu has instructions but no settings surface

- **Location:** `ui/screens.py::MainMenuScreen`.
- **Reproduction:** the menu exposes Quick Race, Championship, Algorithm Lab,
  Dashboard and Quit plus one keyboard-help sentence. There is no settings
  action for laps, circuit/race configuration, audio/display, or controls.
- **Expected (if “instructions/settings” requires both):** a minimal accessible
  settings/instructions view, with any mutable race settings validated before
  engine construction.
- **Actual:** static instructions exist; settings do not.
- **Smallest correction:** clarify the requirement interpretation. If settings
  are required, add a small keyboard/mouse settings panel rather than storing
  mutable configuration in rendering code.

### Review conclusion

The five screen classes exist, draw headlessly, share authoritative models and
algorithms, retain fixed-step simulation, and can complete a Quick Race through
the screen manager. Stage 7 is nevertheless **not acceptance-complete**.
REV7-01 and REV7-02 fail explicit testing/Lab requirements; REV7-03 through
REV7-06 leave required screen information or controls incomplete. REV7-07 is
stale traceability, and REV7-08 needs a requirement decision. No later-stage
feature was started, and no visual-usability claim is made.

## Stage 7 audit resolution — 20 November 2026

All eight Stage 7 code/documentation findings are resolved. The review above
remains the historical defect record; this section supersedes its former
“not acceptance-complete” conclusion for automated behavior. Real-display
manual observation remains explicitly pending rather than being claimed.

| Finding | Resolution and regression evidence |
|---|---|
| REV7-01 | Added `tests/test_ui.py` with all-five registration/draw/navigation, settings, planner, full race, dynamic oil, Lab, Dashboard and quit coverage. Added `docs/MANUAL_PLAYTEST.md`; every real-display box remains unchecked until observed. |
| REV7-02 | Added optional production trace sinks to DP, greedy, backtracking, Kruskal and all three sorts. Lab frames now replay actual state transitions; graph algorithms retain their existing traces and event heap frames record each real insert/extract. Trace buffers remain capped at 240 and playback at eight steps per render update. |
| REV7-03 | Track Explorer now cycles bounded DFS alternatives, displays the actual vertex sequence and exact scalar cost, and overlays the chosen alternative in pink beside the optimized route. |
| REV7-04 | Racing now shows numbered/clickable outgoing roads with edge ID, destination, state, shortcut flag and effective scalar cost from the same legal neighbor tuple used by commands. |
| REV7-05 | Oil-modified edges have a distinct tested renderer state/color; event feedback resolves IDs to event type/target and the race legend lists blocked, restricted and oil edges. |
| REV7-06 | Dashboard now pages through `Championship.race_history` and shows each position, finish/unfinished state, fastest lap and awarded points alongside aggregate standings/statistics/top-k/champion. |
| REV7-07 | README, architecture, decisions, requirements and progress now describe the implemented Stage 7 UI, mappings, verification and honest manual limitation. |
| REV7-08 | Main Menu now exposes an accessible Instructions/Settings panel for two/three laps and manual/automatic human routing; settings are validated through `RaceConfig` when the next engine is created. |

### Stage 7 post-fix verification

Executed with `.venv312\Scripts\python.exe` (Python 3.12.10, pygame-ce 2.5.8):

| Check | Actual result |
|---|---|
| Focused UI plus affected algorithm/regression suites | **62 passed in 7.62s** |
| Full regression suite | **125 passed in 8.18s** |
| Five-screen dummy-driver draw | Main, Explorer, Racing, Lab and Dashboard all drew without exception |
| Complete UI-managed Quick Race | Complete; authoritative result recorded and Dashboard history available |
| Lab production traces | All 12 entries execute; trace frame counts are bounded (3–46 in the shipped fixture) and sorting outputs agree |
| Byte compilation | Exit code 0, no diagnostics |
| `pip check` | `No broken requirements found.` |
| Dependency/source audit | No Pygame imports in algorithms/models/engine/generation; no `heapq`, `sorted()`, or `.sort()` substitution in production assessed modules |

### Remaining manual limitation

Visual usability, real keyboard feel, mouse hit targets, display scaling and a
human-completed manual-routing race were **not observed** in this environment.
They remain unchecked in `docs/MANUAL_PLAYTEST.md`. Automated evidence proves
reachability and behavior, not subjective visual quality.

## Completed in Stage 8 — 20 November 2026

- Added a shared `perf_counter_ns()` harness that enforces at least one untimed
  warm-up and five measured repetitions. Per-run setup is outside the timed
  callable; timer units and actual platform clock resolution are distinguished.
- Added fixed-seed, headless studies using the authoritative BFS/DFS,
  Dijkstra/A*, DP/greedy, event queue, championship sorts, top-k, cost models,
  shipped circuits, and total comparator. No rendering or duplicate algorithm
  implementation is in the benchmark path.
- Experiment 1 covers 50/100/200/400-vertex graphs at edge factors 2 and 8,
  with independent minimum-edge and Kahn cycle checks plus component checks.
- Experiment 2 covers three generated sizes, all three shipped circuits, and
  all four presets. Every Dijkstra/A* optimal cost pair matched. A* expanded
  fewer vertices in 115 of 120 measured A* rows; equal/greater cases remain in
  the data rather than being filtered.
- Experiment 3 includes the supplied 30-versus-48 example, two additional
  strict greedy losses, generated 8/16/32/64-item cases, and exhaustive DP
  verification through 16 items.
- Experiment 4 covers 100/500/1000/5000 events, equal timestamps/priorities
  resolved by unique insertion sequence, lazy cancellations, and an explicit
  scheduled expiration. Insertion includes new-queue construction; extraction
  prefill is outside timing.
- Experiment 5 covers 100/500/1000/2500 records in random, sorted, reverse, and
  duplicate-heavy orders, all three manual sorts, and heap top-k for `k=5` and
  approximately `0.9n`. Every output matched the common complete ranking.
- Added raw CSV, grouped mean/median/sample-standard-deviation/min/max CSV,
  environment/config JSON, Agg-backend PNG chart, and structured Markdown
  report exports. Every report contains objective, environment, inputs/sizes,
  procedure, metrics, results/chart, interpretation, theory separation,
  limitations, and conclusion.

### Stage 8 measured evidence

Command: `.venv312\Scripts\python.exe -m experiments.run_all --profile standard --output experiments/results/latest`

Actual outcome: **5 studies, 850 raw measured rows, 23 exported files**. All
850 rows have `correct=True`. The recorded environment is CPython 3.12.10 on
Windows 11 AMD64, QueryPerformanceCounter resolution `1e-7` seconds,
Matplotlib 3.11.2, Pygame-ce 2.5.8, and pytest 9.2.0. These are detected values,
not inferred hardware claims.

### Stage 8 measurement limitation found

The underlying custom binary heap has logarithmic push/pop behavior, but
`EventQueue.insert` currently scans queued events to reject duplicate insertion
sequences. Therefore measured wrapper insertion is `O(n)` and filling the
queue is `O(n^2)`, not a pure heap-only `O(n log n)` fill. The Experiment 4
report states this explicitly; the data is not relabeled as heap-only timing.
Changing the earlier event-queue implementation was outside Stage 8 scope.

### Stage 8 verification

- Focused experiment tests initially passed: **2 passed in 7.45s**.
- Final full regression suite after the corrected export: **127 passed in
  12.58s**.
- Byte compilation completed with exit code 0 and no diagnostics; `pip check`
  reported `No broken requirements found.`
- Standard export completed successfully with the exact configuration in
  `experiments/results/latest/config.json`.
- Correctness, summaries, charts, and file writing execute outside measured
  algorithm calls.
- Generated result files are ignored by Git intentionally; retain the complete
  results directory with a submission to preserve measured evidence.

## Independent Stage 8 senior review — 20 November 2026

### Review scope and evidence

Reviewed only Section 7 plus directly related Sections 5.4, 5.5 and 6,
`AGENTS.md`, the Stage 8 harness/studies/exporter, generated standard-profile
artifacts, experiment tests, and the traceability matrix. No Stage 9 work or
unrelated implementation change was made.

Commands and actual outcomes:

- `.venv312\Scripts\python.exe -m pytest tests\test_experiments.py -q`:
  **2 passed in 4.96s**.
- `.venv312\Scripts\python.exe -m pytest -q`:
  **127 passed in 12.52s**.
- `.venv312\Scripts\python.exe -m pip check`:
  **No broken requirements found.**
- Standard export inspection: five raw CSV files contain **850 rows** and no
  row has `correct` other than `True`; this verifies the exported field, not an
  independent re-execution of every assertion.

### Findings

#### REV8-01 — High — EventQueue insertion violates the specified heap complexity

- **Verified fact / location:** `engine/events.py::EventQueue.insert`, especially
  the `any(... for existing in self._events.values())` duplicate-sequence scan.
- **Reproduction:** inspect lines 50–65 or run Experiment 4. The standard export
  reports mean insertion time rising from 957,140 ns at 100 events to
  1,689,903,160 ns at 5,000 events. Independently of noisy timings, the source
  performs an O(n) scan before each heap push.
- **Expected:** Section 5.4 specifies O(log n) priority-queue insert/extract.
- **Actual:** the underlying heap push is O(log n), but the public event-queue
  insertion used by the race and experiment is O(n); filling n events is O(n²).
  The report discloses this, but disclosure does not satisfy the stated bound.
- **Smallest correction:** maintain a set of all used insertion sequences, check
  it in O(1), and preserve sequences in that set after extraction so historical
  uniqueness is retained. Add a scaling/structural regression test.

#### REV8-02 — Medium — Required experiment reports contain headings but omit dataset tables and observed analysis

- **Verified fact / location:** `experiments/output.py::_report` and the
  `Study.interpretation` strings in `experiments/studies.py`.
- **Reproduction:** open any generated `*_report.md`. The “Input generation and
  dataset sizes” section says sizes are in the raw CSV but lists no sizes. The
  result section links files and embeds a runtime chart but contains no result
  table. Experiment 1 says “Interpret runtime alongside examined edges” rather
  than discussing the observed growth; Experiment 5 states only theoretical
  bounds and does not interpret measured full-sort versus top-k behavior.
- **Expected:** Section 7 requires each study to include dataset sizes, a result
  table/chart, interpretation, and a separation of measured observations from
  theory. The Stage 8 prompt also requires metrics and useful summaries.
- **Actual:** charts and raw data exist, but the reports defer sizes/results to
  CSV and several “interpretations” are generic instructions or theory. All
  summary CSVs aggregate runtime only; visited/examined/expanded/relaxed/heap
  operations/cost/benefit/state/comparison metrics remain unsummarized.
- **Smallest correction:** generate a compact per-study table containing sizes,
  mean/dispersion and the required counters/outcomes, then derive explicit
  observations (including the one equal-expansion A*/Dijkstra case and actual
  top-k/full-sort comparisons) without inferring complexity from timings.

#### REV8-03 — Medium — DFS examined-edge counter does not cover the timed DFS analysis

- **Verified fact / location:** `experiments/studies.py::experiment_1` times
  `analyze_dfs`; `algorithms/dfs.py::analyze_dfs` reports counters updated by
  `_traversal`, while `_weak_components` and `_has_cycle` perform additional
  adjacency scans without updating them.
- **Reproduction:** the 50-vertex/100-edge sparse raw row reports exactly 100 DFS
  examined edges, even though the timed call also executes component and cycle
  passes. The same one-pass count appears for every Experiment 1 DFS case.
- **Expected:** the recorded examined-edge metric should describe the operation
  whose runtime is measured, or the report must explicitly scope it to the
  traversal phase.
- **Actual:** runtime covers the complete DFS analysis but `examined_edges`
  covers only traversal, making runtime/counter interpretation misleading.
- **Smallest correction:** either count adjacency examinations in all timed DFS
  analysis passes, with sub-counters if useful, or time/report traversal and
  analysis separately and label the existing counter precisely.

#### REV8-04 — Medium — Stage 8 tests do not enforce the claimed report/schema coverage

- **Verified fact / location:** `tests/test_experiments.py::test_all_five_quick_studies_export_reproducible_artifacts`.
- **Reproduction:** the test checks only non-empty files, at least five raw rows,
  `correct=True`, and the presence of `## Limitations`. Removing Objective,
  Environment, dataset sizes, Procedure, Metrics, Interpretation, Conclusion,
  required case families, or required metric columns would not fail it.
- **Expected:** tests supporting R7-01 through R7-08 should verify the five case
  matrices, required raw fields, five-run groups, summary statistics, all report
  headings, and known correctness outcomes/counterexamples.
- **Actual:** production prechecks catch several algorithm failures, but export
  and report regressions can pass. The traceability claim “artifact/report-
  section test” is therefore stronger than the test.
- **Smallest correction:** parameterize required cases/columns/headings, assert
  every summary group has five samples and correct statistics, and assert the
  supplied DP result plus Dijkstra/A* and sort/top-k agreement from exported
  rows rather than trusting the literal `correct` field.

#### REV8-05 — Medium — Required measured artifacts are ignored and can disappear from a Git-based handoff

- **Verified fact / location:** `.gitignore` entry `experiments/results/` and
  traceability row R9-21 in `docs/REQUIREMENTS.md`.
- **Reproduction:** `git check-ignore -v experiments/results/latest/01_raw.csv`
  identifies `.gitignore:13`; the same applies to reports, charts, configuration
  and environment metadata. `git status` therefore cannot show the required
  results as deliverables.
- **Expected:** published raw measurements and experiment results survive the
  normal project handoff described by the repository.
- **Actual:** files exist locally and are reproducible, but are excluded from a
  Git-based archive unless manually copied. R9-21 is marked Implemented.
- **Smallest correction:** track one frozen standard result set (or move it to a
  tracked report-artifact directory) while continuing to ignore transient runs.
- **Assumption explicitly separated:** this becomes a lost-deliverable defect if
  submission is assembled from tracked files. A filesystem ZIP that explicitly
  includes ignored files would retain them; the submission workflow is not yet
  known.

#### REV8-06 — Low — Insertion timing retains every prior filled queue

- **Verified fact / location:** `experiments/harness.py::benchmark` stores each
  returned result in `samples`; Experiment 4 insertion returns the complete
  `EventQueue` from `experiments/studies.py::_fill_queue`.
- **Reproduction:** during a five-run 5,000-event insertion case, all five queue
  heaps/dictionaries remain reachable until the case completes. Other study
  results are much smaller immutable records.
- **Expected:** measured repetitions should avoid growing retained state that can
  change allocator/garbage-collector conditions between runs.
- **Actual:** insertion runs accumulate large queue results even though only
  runtime is exported for that phase.
- **Smallest correction:** make the timed insertion callable return an O(1)
  scalar such as `storage_size`, or add a result projection so the harness does
  not retain the full queue.

#### REV8-07 — Low — Traceability remains stale outside the new R7 rows

- **Verified fact / location:** `docs/REQUIREMENTS.md` row R9-05 remains
  `Planned`, although `tests/test_championship.py` covers empty/singleton,
  random, sorted, reverse and duplicate-heavy records and Stage 8 repeats the
  four nontrivial distributions. R7-08 is marked Implemented despite REV8-02.
- **Reproduction:** compare the cited row with tests at
  `test_all_manual_sorts_match_independent_oracle` and
  `test_all_manual_sorts_handle_empty_and_singleton`.
- **Expected:** traceability status and evidence match current code and honest
  acceptance state.
- **Actual:** one fulfilled sorting-test row is stale, while the experiment-
  report row is overstated.
- **Smallest correction:** mark R9-05 Implemented with exact tests, and mark
  R7-08 Partial until the report-content gap is corrected.

### Review conclusion

The five studies execute deterministically with fixed inputs, use the shared
production implementations, export raw measurements, and pass all current
tests. Stage 8 is **not acceptance-complete** because REV8-01 contradicts the
explicit priority-queue complexity and REV8-02 leaves required report content
incomplete. REV8-03 and REV8-04 weaken metric validity and regression evidence;
REV8-05 is a conditional delivery risk. No fixes were applied during this
independent review.

## Stage 8 audit resolution — 21 November 2026

All seven independent-review findings above are resolved. The historical audit
remains as the defect record; this section supersedes its former “not
acceptance-complete” conclusion.

| Finding | Resolution and regression evidence |
|---|---|
| REV8-01 | `EventQueue` now keeps historically used insertion sequences in a set. Validation is O(1), followed by the custom heap's O(log n) push; sequences remain reserved after extraction. A regression test proves historical duplicate rejection. |
| REV8-02 | Metric-aware summaries now retain required counters/outcomes alongside mean, median, sample standard deviation, min and max runtime. Every generated report lists exact sizes/cases/presets/k values, embeds a metric result table and chart, and derives concrete measured observations separately from theoretical bounds. |
| REV8-03 | DFS counters now include adjacency examinations performed by traversal, weak-component, cycle, dead-end/reachability and bounded-path analysis. A two-vertex regression proves the three always-run passes total six examined arcs. |
| REV8-04 | Experiment tests now enforce required case/algorithm matrices, raw schemas, five-run groups, exact summary statistics, every report heading, explicit size/table content, the supplied 30-versus-48 result, Dijkstra/A* cost agreement, and artifact readability. |
| REV8-05 | `.gitignore` now ignores transient result directories while explicitly retaining `experiments/results/latest/**`. The frozen 23-file standard export is visible to `git status` for normal tracked-file delivery. |
| REV8-06 | The insertion timing callable returns only the queue's O(1) `storage_size`; prior filled queues are no longer retained across measured repetitions. Queue construction and insertion remain inside the intended timed boundary. |
| REV8-07 | R9-05 now maps the implemented empty/singleton and four-distribution sorting tests. R7-03, R7-06, R7-08, R9-21 and the heap mapping now cite the corrected counters, reports, artifact policy and tests. |

### Corrected standard export

Command:

`.venv312\Scripts\python.exe -m experiments.run_all --profile standard --output experiments/results/latest`

Actual outcome: **5 studies, 850 raw measured rows, 23 trackable export files**;
all 850 rows have `correct=True`. The corrected Experiment 2 report identifies
23 fewer-expansion conditions, one equal condition and zero greater conditions
without multiplying conclusions by timing repetitions. Experiment 4 now
measures the corrected public O(log n) insertion path rather than the former
linear validation scan.

### Post-resolution verification

- Focused event/DFS/experiment suite: **25 passed in 5.84s**.
- Full regression suite: **130 passed in 13.95s**.
- Byte compilation: exit code 0 with no diagnostics.
- `pip check`: `No broken requirements found.`
- Assessed algorithm source audit: no `heapq` or `networkx` substitution; no
  built-in `sorted()`/`.sort()` in `algorithms/`.

Stage 8 is acceptance-complete after these corrections. No later stage was
started.

## Stage 9 final requirements audit — 21 November 2026

Read the complete `PROJECT_REQUIREMENTS.md` and audited all 139 mandatory
traceability IDs. Final verdicts and exact evidence are in
`docs/FINAL_AUDIT.md`; unresolved work is consolidated in
`docs/REMAINING_ISSUES.md`.

### Mandatory verdict summary

| Verdict | Count | Meaning in this audit |
|---|---:|---|
| PASS | 120 | Inspected implementation/artifact plus executable evidence. |
| FAIL | 0 | No verified mandatory behavior contradicts the specification. |
| MISSING | 12 | Technical-report structure/PDF and dependent complete-deliverable rows are absent. |
| BLOCKED | 7 | Team identity/contribution/submission, real-display or final-archive evidence requires user/external action. |

The project is therefore **not submission-complete** despite passing automated
implementation QA.

### Defect found and smallest fix

The final integration audit found that DP and greedy recommendation algorithms
were implemented and tested but not invoked by gameplay/user-facing planning;
only the Algorithm Lab and tests called them. Track Explorer now calls the
authoritative `recommend_nitro_pickups` workflow for both methods against the
current circuit/checkpoint/service/fuel state and displays selected pickup IDs,
benefit and physical feasibility. No selection logic was copied into UI. A UI
regression asserts both production methods and their feasible scalar budgets.

### New final regressions

`tests/test_final_audit.py` now proves:

- exactly three distinct validator-approved circuits with >=10 checkpoints and
  >=2 shortcuts each;
- at least one shipped circuit changes route across cost presets;
- checkpoint-aware A* and Dijkstra return equal optimal scalar cost for all
  three circuits and all four presets;
- exactly five screen IDs and all 12 Lab entries with exact production callable
  identity;
- two independently constructed complete three-race championships produce
  identical snapshots, events, racer strategies and standings.

### Executable evidence

Built with Python 3.12.10 and PyInstaller 6.22.3:

`python -m PyInstaller --noconfirm --clean --onefile --name SmartRacingChampionship main.py`

`dist/SmartRacingChampionship.exe --headless-smoke` returned **exit 0** on the
Windows 11 AMD64 build machine. Size: **27,809,373 bytes**. SHA-256:
`22E225C9D8946603BD4882EE018394ED4272C011D07F192153A6267D77898536`.
No cross-machine claim is made.

### Final automated evidence

- Dedicated complete championship replay: **1 passed in 0.74s**.
- Full regression suite: **134 passed in 12.25s**.
- Byte compilation: exit code 0, no diagnostics.
- `pip check`: `No broken requirements found.`
- Experiment export: **850 rows**, zero rows with `correct != True`.
- Mandatory-matrix self-audit: **139 required IDs, 139 verdict rows, zero
  missing/extra IDs**.
- Source boundaries: no Pygame imports below UI; no `heapq`, NetworkX,
  `sorted()` or `.sort()` substitution in assessed algorithms.

### Manual/external evidence

`docs/MANUAL_PLAYTEST.md` now separates five automated checks actually
performed from all unchecked real-display actions. Real-display usability,
cross-machine executable behavior, team identities/contributions, the complete
technical-report PDF, final correctly named ZIP and Classroom submission remain
unverified. Stage 9 stops with those gates explicit rather than claiming full
completion.

## Post-audit pytest environment repair (2026-11-21)

A user test run reported 133 passes, one fixture setup error, and two cache
warnings. The failing paths were owned by a separate restricted Windows tool
account: `%TEMP%\pytest-of-Aliyah_NB` and the legacy repository
`.pytest_cache`. Application code and test assertions were not implicated.

Added `pytest.ini` so pytest uses ignored repository-local
`.pytest-user-tmp` and `.pytest-user-cache` paths. Verification used separate
tool-only paths to leave the configured paths available for the user's first
normal run: `python -m pytest --basetemp=.pytest-codex-tmp -o
cache_dir=.pytest-codex-cache` — **134 passed in 14.30s**, with no warnings.
The final exact user command, `.venv312\Scripts\python.exe -m pytest`, then
completed with **134 passed in 11.81s**, also with no warnings.

## Independent complete-project audit refresh (2026-11-21)

- Read all 14 pages of the authoritative `Project.pdf` and the complete
  Markdown transcription; found no substantive requirement mismatch.
- Reinspected source boundaries, all 12 shared Lab implementations, circuits,
  five screens, race/championship integration, experiments and deliverables.
- Clean isolated full suite: **134 passed in 14.78s**, no warnings.
- Fresh three-race headless championship completed deterministically; racer 3
  was champion with 65 points.
- Packaged executable headless smoke returned 0; SHA-256 remains
  `22E225C9D8946603BD4882EE018394ED4272C011D07F192153A6267D77898536`.
- Published `docs/FINAL_IMPLEMENTATION_REPORT.md`. Verdict remains: mandatory
  code implementation passes automated QA, but the technical report PDF,
  real-display/cross-machine evidence, final identity-based ZIP and external
  submission actions are not complete.
