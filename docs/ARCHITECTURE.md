# Architecture

## Goals and constraints

The application is a deterministic graph-racing simulation whose algorithms
also power the visual Algorithm Lab. Pygame is a presentation/input dependency,
not a domain dependency. The architecture keeps pure algorithms, mutable race
state, persistence, presentation, and offline experiments separable and uses
one authoritative implementation for every rule.

## Dependency direction and data flow

```text
versioned JSON track files
          |
          v
models + boundary validation <------ generation + validator
          |                                  |
          v                                  v
pure algorithms <---- optional trace ---- Algorithm Lab presenter
          |
          v
engine (fixed-step race, events, scoring)
          |
          +----> UI read-only view models / commands
          +----> race results / championship state
          +----> experiment fixtures and counters
```

Allowed dependency direction:

- `models` uses the standard library only.
- `algorithms` may depend on model protocols/value objects and trace protocols,
  but never Pygame or UI modules.
- `generation` uses models and the manual MST/backtracking algorithms.
- `engine` uses models and algorithms; it never draws or polls hardware input.
- `ui` uses engine/model public APIs and Pygame. It translates input into
  explicit commands and renders snapshots; it does not own game truth.
- `experiments` calls the same algorithms and data structures used by gameplay.
- `main.py` is the composition root.

## Module boundaries

| Package | Responsibility | Must not own |
|---|---|---|
| `algorithms/` | BFS, DFS, Dijkstra, A*, DP, greedy, custom heap, sorting, and optional trace/counters | Rendering, timers based on wall-clock gameplay, duplicated model rules |
| `models/` | Graph, vertex, edge, racer, event, result, championship, configuration, immutable identifiers/enums | Pygame objects or screen state |
| `engine/` | Fixed-step race state transitions, legal movement, checkpoints/laps, fuel/nitro, event effects, opponent policies, scoring/comparator | Drawing and direct keyboard/mouse access |
| `generation/` | Seeded candidate generation, MST backbone, extra edges, backtracking placement, validation/retry | UI or unchecked persistence |
| `ui/` | Five screens, navigation, commands, drawing, Algorithm Lab presentation | Alternative algorithm implementations or authoritative simulation state |
| `data/tracks/` | Versioned, validated circuit definitions | Executable logic |
| `experiments/` | Reproducible inputs, untimed correctness checks, timings, counters, CSV, offline charts | Rendering inside timed regions or fabricated results |
| `tests/` | Unit, edge, property-style oracle, integration, deterministic replay, and smoke tests | Production behavior |

## Core model plan

- `Vertex`: unique integer ID, coordinates, type, optional checkpoint order,
  active service state.
- `Edge`: unique ID, endpoints, non-negative distance/base time/fuel, difficulty
  1..5, status, shortcut and direction flags. Dynamic effects are separate from
  immutable base fields.
- `TrackGraph`: adjacency lists plus ID indexes; updates status/service state
  without rebuilding. Neighbor iteration has deterministic ID ordering.
- `CostPreset`/`CostModel`: one normalized, non-negative scalar cost function
  used by Dijkstra, A*, candidate comparisons, and displayed values.
- `Racer`/`RacerRaceState`: identity/strategy separated from mutable position,
  edge progress, fuel, nitro, lap/checkpoint progress, time, finish/DNF state.
- `Event`: immutable identity, type, trigger simulation time, priority, insertion
  sequence, target, duration, cancellation marker/reference.
- `ActiveEffect`: effect identity and expiry retained independently so overlap is
  reversible without erasing other effects.
- `RaceResult` and `ChampionshipEntry`: fields in Section 3.2, with one shared
  total comparator for merge/quick/heap sort and top-k.
- Configuration objects contain all approved numeric rules; no mutable module
  globals hold game state.

### Stage 2 realized interfaces

- `models.graph.Vertex` and `Edge` are frozen validated records. Python-safe
  `from_id`/`to_id` names represent the specification's `from`/`to` fields.
- `TrackGraph` owns vertex/edge indexes and ordered adjacency lists of `Arc`
  records. Blocking/restricting an edge or toggling a service replaces only the
  indexed record and leaves topology intact.
- `models.costs.CostModel` returns raw effective distance, seconds, fuel units,
  difficulty penalty, and obstacle penalty plus the normalized scalar. Blocked
  edges have no cost because they are not traversable; Restricted multiplies
  effective time by the documented 1.5 default.
- `algorithms.common` defines counters, immutable trace steps, a trace sink, and
  structured unweighted/DFS/weighted results. A `TraceCollector` makes optional
  steps part of returned results for the future Algorithm Lab.
- `algorithms.heap.BinaryMinHeap` is manual; Dijkstra/A* use duplicate entries
  with stale-entry rejection rather than a library decrease-key operation.
- `engine.checkpoints.advance_checkpoint_progress` is the authoritative ordered
  credit function. `engine.routing.plan_checkpoint_route` calls it and plans one
  shortest-path leg per remaining checkpoint, then the lap boundary.

### Stage 2 complexity contracts

| Operation | Time | Auxiliary space |
|---|---:|---:|
| Adjacency storage | — | `O(V+E)` |
| BFS traversal/path | `O(V+E)` | `O(V)` |
| One DFS traversal/cycle/components pass | `O(V+E)` | `O(V)` |
| Bounded simple-path enumeration | exponential worst case, stopped by count/length limits | `O(V)` recursion/path state plus returned paths |
| Binary-heap push/pop/peek | `O(log n)` / `O(log n)` / `O(1)` | `O(n)` heap |
| Dijkstra | `O((V+E) log V)` for simple graphs (`log E = O(log V)`) with stale entries skipped | `O(V+E)` worst case including duplicate heap entries |
| A* | worst case comparable to Dijkstra; heuristic-dependent | `O(V+E)` worst case including reopened/duplicate heap entries |
| Checkpoint route with `L` legs | sum of the selected shortest-path costs over `L` searches | sum/peak of leg result and search state |

### Stage 3 resource interfaces

- `algorithms.selection.SelectionItem` gives each indivisible pickup a unique
  integer ID, integer scalar cost, and integer benefit. The pure DP and greedy
  implementations share `SelectionResult`; neither knows about fuel or nitro.
- `algorithms.dp.knapsack_01` retains the full table and take decisions so item
  reconstruction and exact state counts are available to gameplay, experiments,
  and the Algorithm Lab.
- `models.resources.ResourceRules` is the frozen source for fuel capacity,
  difficulty multiplier, station limit/time, and nitro capacity/speed/duration/
  fuel multiplier. `models.costs.CostModel` uses the same difficulty-adjusted
  fuel value for routing's `F(e)`.
- `engine.resources` applies those rules to legal route edges. Nitro progress is
  calculated as a fraction of an edge, unused window time carries forward, and
  insufficient fuel rejects entry to the next edge.
- `engine.resource_planner` validates stations against an authoritative
  `RoutePlan`. Nitro pickup candidates must be active and have a reachable
  checkpoint-neutral round trip. The default Knapsack budget is integer tenths
  of detour seconds; fuel and nitro slots are validated separately afterward.
- Refuelling DP from Section 5.3 remains a recommended extension, not a hidden
  mandatory dependency of the implemented 0/1 Knapsack feature.

For Knapsack, `dp[i][b]` is the best benefit using the first `i` items within
integer detour-time budget `b`. The base row is `dp[0][b] = 0`. If item cost
`c_i > b`, the state copies `dp[i-1][b]`; otherwise it is the maximum of that
value and `dp[i-1][b-c_i] + v_i`. Reconstruction follows stored take decisions
backward. Zero-cost items still use the previous row, so each can be selected at
most once. The `O(mB)` bound is pseudo-polynomial in numeric budget `B`, and a
smaller time unit increases `B` and the table proportionally.

### Stage 3 complexity contracts

| Operation | Time | Space |
|---|---:|---:|
| 0/1 Knapsack with reconstruction | `O(mB)` | `O(mB)` |
| Greedy explicit ratio ordering | `O(m²)` | `O(m)` |
| Edge fuel/nitro calculation | `O(1)` | `O(1)` |
| Simulate a route of `p` edges | `O(p × d)` with current adjacency lookup (`d` local out-degree) | `O(p)` returned traversal records |
| Validate refuelling | `O(p)` route-membership check | `O(1)` |
| Build `r` pickup candidates | one base route plus `2r` Dijkstra searches | candidate paths/results |

### Stage 4 event and circuit interfaces

- `models.events.Event` is immutable and derives the six exact Section 4.5
  priorities from its type. `engine.events.EventQueue` stores it in the shared
  manual heap by `(trigger_time, priority, insertion_sequence)` and performs
  lazy cancellation. Cancelled entries consume heap memory until they reach the
  top; this avoids arbitrary-index heap deletion.
- `EventEngine.process_next_batch` extracts and applies the whole earliest
  due-time batch before returning a single route-recalculation signal. Temporary
  events schedule explicit expiry events. Active effects are indexed by source
  event ID and aggregate from immutable base state, so one expiry cannot erase
  another overlapping effect.
- `algorithms.mst.kruskal_mst` uses union-find and the custom heap to return an
  MST or an explicit minimum forest. The circuit builder accepts only a
  connected MST backbone, then adds alternative/cycle roads and directed
  shortcuts.
- `generation.backtracking.place_roles_with_retries` assigns checkpoints,
  services, a dead end, and an obstacle anchor under unique-vertex, degree,
  hop-spacing, seed, and hard node constraints. The obstacle is materialized on
  a non-MST, non-shortcut road so it cannot compromise the backbone. The builder
  advances deterministic seeds after either placement failure or validator
  rejection, up to the configured retry limit.
- `generation.builder` constructs the three predefined, code-authored circuit
  templates through that MST/backtracking pipeline. This supplies functional
  roles for the mandatory algorithms without claiming the optional user-facing
  automatic generator from Section 8.
- `generation.validator.validate_circuit` checks content, weak connectivity,
  cycle/dead-end/branch topology, directed ordered-checkpoint reachability,
  finish-to-start lap return, alternate paths, full-tank feasibility, event
  targets, MST record, and survival of the scheduled road closure.

### Stage 4 complexity contracts

| Operation | Time | Auxiliary space |
|---|---:|---:|
| Event insert/extract/peek | `O(log n)` / amortized `O(log n)` including cancelled-top removal / `O(1)` before lazy removals | `O(n)`, including cancelled entries not yet popped |
| Apply one event batch of `b` events and recompute affected targets | `O(b log n + a)`, where `a` scans active effects for affected targets | `O(n)` queued/active events |
| Kruskal with custom heap and union-find | `O(E log E)` plus near-linear union-find work | `O(V+E)` |
| Backtracking placement | exponential in placement requests in the worst case, bounded by node/retry limits | `O(D+r+V)` auxiliary state plus graph storage, where `D` is total copied domain size and may be `O(rV)` |
| Circuit validation | polynomial graph/search/resource checks plus bounded DFS alternatives | dominated by repeated `O((V+E) log V)` route searches |

### Stage 5 headless race interfaces

- `models.race.RaceConfig`, `RaceCommand`, `RacerState`, and immutable snapshot
  records contain the authoritative fixed-step configuration, command order,
  vertex/edge position, progress, route, resources, lap/checkpoint state,
  elapsed/lap/finish time, fastest completed lap, strategy, waiting, finish,
  and DNF state.
- `engine.race.RaceEngine` clones the circuit graph so separate replays cannot
  contaminate each other. A rational frame accumulator converts arbitrary
  render/frame durations into an integer count of fixed simulation ticks. Each
  tick is internally subdivided at commands, events, stop completions, racer
  arrivals, and the exact race deadline so timestamp ordering is not rounded to
  the tick boundary.
- Human input is a queued command API for route selection, replanning, nitro,
  and refuelling. Dynamic command failures are recorded on racer state; input
  never mutates physics or graph state directly.
- Edge entry validates direction/status and reserves the complete traversal
  fuel. `calculate_edge_traversal` supplies effective time, partial-edge nitro
  duration, and fuel. Position advances only along that stored edge traversal.
- `engine.opponents` uses the production checkpoint planner/Dijkstra. Circuit
  metadata stores and validates opponent 1's fixed main, return, and blockage
  detour routes; opponent 2 approaches the designated legal shortcut once per lap;
  opponent 3 optimizes distance only and recomputes after graph changes.
- Below 25% fuel, opponents route only to stations reachable with their current
  fuel and use the shared 40-unit/5-second refuelling rule. A human unable to
  leave an active station waits for a refuel command instead of becoming DNF.
  Pickups and nitro capacities use the same Stage 3 resource functions as the
  human racer; pickup collection is committed through the event engine so a
  stale expiry cannot reactivate a consumed pickup.
- A racer already traversing an edge when it closes completes that stored edge.
  Remaining routes are invalidated. Unreachable racers visibly wait while
  queued events may restore a route, otherwise become DNF; the configured time
  limit prevents silent indefinite waiting.

### Stage 5 complexity contracts

For `R=4` racers and at most `K` command/event/stop/arrival boundaries within a
fixed tick, movement and boundary processing is `O(RK)` before route searches.
A route-update tick additionally includes the selected shortest-path/checkpoint-leg searches, each
`O((V+E) log V)` with the manual heap. State is `O(R+V+E+Q)`, where `Q` is
queued commands/events; immutable snapshots add `O(R)` per captured snapshot.

### Stage 6 championship pipeline

- `models.championship` contains validated immutable race performances, awards,
  scored races, and aggregate standings. It has no simulation or rendering
  dependency.
- `engine.championship.score_race` applies the Section 4.2 race order and the
  complete top-ten points table. Finishers precede unfinished racers; exact
  finish ties use racer ID. Unfinished racers receive zero points and contribute
  `field size + 1` to their championship finish-position sum.
- `compare_championship_standings` is the only championship comparator: points
  descending, wins descending, finish-position sum ascending, best fastest lap
  ascending, then racer ID ascending. Missing fastest laps act as positive
  infinity.
- `Championship` accepts validated result records or adapts authoritative
  completed `RaceSnapshot` objects, rejects in-progress snapshots before any
  mutation, enforces a stable roster, aggregates three races, and exposes the
  same records to all ranking and top-k algorithms. Snapshot scoring carries
  the between-lap return flag so checkpoints from a completed lap are not
  credited again as current-lap progress.
- `algorithms.sorting` implements stable Merge Sort, deterministic median-of-
  three/three-way Quick Sort, and in-place Heap Sort. Each result reports the
  number of comparator calls. `algorithms.top_k` uses a size-`k` custom binary
  comparator heap and returns records in the same complete order.

### Stage 6 complexity contracts

| Operation | Time | Auxiliary space |
|---|---:|---:|
| Race ordering / stable Merge Sort | `O(n log n)` all cases | `O(n)` |
| Three-way Quick Sort | average `O(n log n)`, worst `O(n²)` | average `O(log n)`, worst `O(n)` recursion |
| Heap Sort | `O(n log n)` all cases | `O(1)` heap state after the working copy |
| Size-`k` top-k | `O(n log k)` for `k>0` | `O(k)` |
| Aggregate one race | `O(n log n)` due to race ordering | `O(n)` |

The Python APIs copy the caller's sequence before mutating it; “in-place Heap
Sort” refers to heap construction and extraction within that working array.
The independent built-in sort appears only in tests as an oracle.

Fastest-lap timing begins at Start and ends at Finish after ordered checkpoint
completion. The Finish-to-Start transfer required before the next lap remains
part of total race time but is excluded from both adjacent lap measurements.

## Fixed-step simulation

Rendering supplies elapsed real time to a loop accumulator. The engine advances
only by a fixed configured `dt` (proposed `1/60` second) and can be stepped
directly in tests without Pygame. At every timestamp boundary inside a tick,
the engine has an explicit order:

1. apply queued human commands by `(triggerTime, insertionSequence)`;
2. process every event due at the current simulation time in complete heap-order batches;
3. resolve same-time arrivals by racer ID, then recompute route decisions;
4. advance every racer synchronously to the next boundary while applying legal
   edge traversal and fuel/nitro effects;
5. resolve services, pickups, checkpoint progress, lap boundary, finish,
   recovery, and DNF transitions;
6. at the exact configured deadline, count arrivals resolved at that timestamp
   and mark every still-active racer DNF before any later motion;
7. produce an immutable/read-only snapshot for presentation at the tick end.

Fractional timing uses one documented representation/tolerance so replay is not
dependent on rendering rate. Simulation tests advance ticks explicitly.

## Deterministic event handling

The custom min-heap key is `(triggerTime, priority, insertionSequence)`.
Insertion sequence is monotonic within a race. Cancelled events stay in the heap
and are skipped when popped (lazy deletion). All same-trigger-time events are
applied before route recalculation. Temporary effects schedule deterministic
expiry events and remain indexed by event ID; the effective edge/service state
is recomputed from base state plus all active effects. Missing or invalid targets
are rejected or reported explicitly rather than silently ignored.

## Algorithm trace API

Every assessed algorithm will accept an optional trace sink and counters object,
conceptually:

```python
class TraceSink(Protocol):
    def record(self, step: TraceStep) -> None: ...
```

`TraceStep` is immutable data such as operation name, involved IDs, frontier or
heap snapshot, and counters. With no sink, only the algorithm result/counters
are produced. Gameplay, Algorithm Lab, and experiments call the same public
function; the lab replays recorded steps and never copies algorithm logic.
Trace collection is excluded from performance timings unless explicitly being
measured.

## Screen integration

The five screens share model/engine services:

1. Main Menu issues navigation/configuration commands.
2. Track Explorer/Route Planner queries graph exploration and routing results.
3. Racing Screen renders engine snapshots and submits player decisions.
4. Algorithm Lab invokes normal algorithm APIs with trace recording enabled.
5. Championship Dashboard consumes authoritative results, comparator, sorts,
   and top-k output.

Screen transitions do not duplicate or mutate championship rules.

### Stage 7 presentation implementation

- `ui.app` owns the 60-FPS render/event loop only. It passes elapsed frame time
  into the selected presenter; `RaceEngine` retains the authoritative rational
  fixed-step accumulator.
- `ui.screens.ScreenManager` owns navigation and presentation session choices
  (selected circuit, two/three laps, manual/automatic human routing). Screens
  read snapshots and submit commands; they do not edit graph/racer truth.
- `ui.rendering` scales logical circuit coordinates into panels and draws only
  original vector primitives. A shared edge-state classifier makes blocked,
  restricted, oil-affected, shortcut and open states explicit and testable.
- Track Explorer invokes production BFS, DFS, Dijkstra, A* and checkpoint
  routing. It displays exact metrics/costs for all presets and overlays a
  bounded selectable DFS alternative without recomputing an algorithm in UI.
- Racing displays interpolated snapshot positions and a numbered/clickable
  list built from the same legal neighbor tuple consumed by route commands.
  Event feedback resolves schedule IDs to type/target descriptions.
- `ui.lab.AlgorithmLabController` registers the production callable/class for
  each of the 12 families. Optional trace sinks were added to DP, greedy,
  backtracking, Kruskal and the three sorts; the no-trace gameplay/generation
  path is unchanged. UI buffers at most 240 trace frames and advances at most
  eight frames per render update.
- Dashboard reads `Championship.race_history`, standings and top-k directly and
  offers all three production sorting methods. No ranking logic exists in UI.

Stage 7 screen work per render frame is `O(V+E+R+L)`, where `L` is the bounded
amount of visible text/trace state. Route/planner recomputation remains the
documented graph-search cost and occurs only on explicit selection changes.
Small Lab fixtures execute synchronously with explicit trace/node bounds; trace
playback itself is bounded independently of render FPS.

## Persistence and validation

Track input is proposed as versioned UTF-8 JSON and experiment output as CSV.
Loaders validate schema version, types, uniqueness, references, non-negative
weights, difficulty ranges, service fields, topology, ordered checkpoint/lap
reachability, alternative routes, and fuel feasibility. Invalid generated or
loaded tracks return actionable validation errors.

## Testing approach

- Pure unit tests use explicit expected paths/orders/costs and independent small
  oracles (exhaustive search for knapsack; simple reference ordering for events
  and ranking) without replacing production algorithms.
- Graph/routing edge cases cover all Section 9.1 cases and deterministic ties.
- Engine tests step simulation time directly and verify complete races, laps,
  checkpoints, fuel/nitro, closures, recovery, DNF, and standings.
- Generator tests validate accepted candidates and assert invalid candidates are
  rejected with reasons.
- Cross-implementation tests require Dijkstra/A* costs and all sorting outputs
  to agree under their stated conditions and comparator.
- Replay tests repeat identical initial state/commands/events and compare every
  authoritative snapshot/result.
- GUI smoke tests initialize, render, and quit; they do not count as gameplay or
  algorithm correctness evidence.
- Experiments separate correctness from timed runs, omit I/O/rendering/delays,
  publish raw data, and record environment and initialization boundaries.

## Stage 8 experiment pipeline

`experiments.studies` creates fixed-seed inputs and performs independent or
cross-implementation correctness checks before calling `experiments.harness`.
The harness executes setup outside the timer, discards warm-ups, and records
each `perf_counter_ns()` duration. `experiments.output` then performs all file
I/O, statistics, report generation, and Agg-backend chart rendering after the
timed work. Gameplay and assessed algorithm modules are imported directly;
there are no benchmark-only copies of the algorithms.

The standard profile covers multiple graph/item/event/record sizes and every
required data distribution. Environment and configuration JSON accompany raw
CSV, metric-aware grouped mean/median/sample-standard-deviation CSV, PNG
charts, and one structured Markdown report per study. Reports derive explicit
dataset-size lists, result tables, and measured observations while keeping
theoretical bounds separate. Timer resolution is recorded separately from its
nanosecond timestamp unit. One frozen `experiments/results/latest/` export is
tracked as a deliverable; other transient result directories remain ignored.

