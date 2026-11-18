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

## Fixed-step simulation

Rendering supplies elapsed real time to a loop accumulator. The engine advances
only by a fixed configured `dt` (proposed `1/60` second) and can be stepped
directly in tests without Pygame. Each tick has an explicit order:

1. apply queued player/AI decisions for the tick;
2. process every event due at the current simulation time in heap order;
3. recompute effective graph state and route decisions once per due-time batch;
4. advance legal edge traversal and apply fuel/nitro effects;
5. resolve vertex arrival, services, pickups, checkpoint progress, lap boundary,
   finish, recovery, and DNF transitions;
6. produce an immutable/read-only snapshot for presentation.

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

