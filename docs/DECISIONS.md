# Design Decisions and Open Questions

This register records choices permitted or left unspecified by
`PROJECT_REQUIREMENTS.md`. Proposed values are **not instructor rules**. A
decision marked **Approval required** must be confirmed by the project team
before the dependent feature is implemented and before experimental datasets
are frozen.

## Status meanings

- **Specified**: directly required by the specification; no team choice.
- **Proposed — approval required**: sensible working default, not yet approved.
- **Deferred**: choose during the named implementation stage, before testing.
- **Unresolved transcription ambiguity**: Markdown text is insufficiently clear;
  consult `Project.pdf` only if implementation depends on it.

## Decision register

| ID | Topic | Proposed decision / known rule | Status and rationale |
|---|---|---|---|
| DEC-001 | Route-cost normalization | `CostReferences` preserves raw units and divides distance by 1000 distance units, effective time by 120 seconds, fuel by 100 fuel units, difficulty penalty `(difficulty-1)` by 4, and obstacle penalty by 5. Circuit configurations may replace these positive references when their frozen ranges are known; nothing is silently clamped. | **Implemented for Stage 2.** One `CostModel` supplies algorithms and future UI. Final circuit-specific references still require approval before experiments. |
| DEC-002 | Route preset weights | Weights sum to 1: Balanced `(0.25,0.25,0.20,0.15,0.15)`, Speed `(0.15,0.55,0.10,0.10,0.10)`, Economy `(0.15,0.15,0.50,0.10,0.10)`, Safety `(0.10,0.15,0.10,0.35,0.30)` for `(D,T,F,R,O)`. | **Implemented for Stage 2.** A test proves Speed and Economy choose different routes; final circuit demonstration remains pending. |
| DEC-003 | Obstacle and restricted-edge cost | Blocked edges are excluded. Restricted edges remain traversable and multiply effective time by 1.5. Base `obstacle_penalty` is non-negative; effective difficulty is `difficulty-1`. All raw effective metrics remain in their original units and feed the same scalar function. | **Implemented for Stage 2.** Independent overlapping event effects are still deferred to the event stage. |
| DEC-004 | A* heuristic | Default A* verifies every traversable edge distance is at least endpoint Euclidean distance, then uses Euclidean distance times the minimum scalar-cost-per-distance ratio. If any proof condition fails or the lower bound is zero, it uses `h=0`. This default is consistent. The implementation also reopens a closed vertex when a better `g` is found, supporting admissible inconsistent custom heuristics. | **Implemented and tested in Stage 2.** Custom heuristic admissibility remains the caller's documented responsibility. |
| DEC-005 | Race laps | Two laps per normal race. | **Proposed — approval required.** Section 4.2 recommends two or three. |
| DEC-006 | Race time limit | Use a configurable simulation-time limit, proposed 8 minutes per race, rather than wall time. | **Proposed — approval required.** The specification permits but does not require a time limit. |
| DEC-007 | DNF and unfinished points | DNF/unfinished racers receive 0 position points; all are still totally ordered after finishers using laps completed (descending), checkpoints completed (descending), elapsed time (ascending), then racer ID (ascending). | **Proposed — approval required.** Section 4.2 explicitly requires the points policy to be stated. |
| DEC-008 | DNF finish-position contribution | For championship tie-breaking, add `number_of_racers + 1` to `sumOfFinishPositions` for a DNF. | **Proposed — approval required.** Needed to make the Section 4.6 comparator total for DNF records. |
| DEC-009 | Bonus points | No bonus points (`bonusPoints = 0`) unless the team approves a rule before experiments. | **Proposed — approval required.** Section 4.6 permits bonuses but requires them to be defined before testing. |
| DEC-010 | Mid-edge closure | A racer already on an edge completes that edge using the effects active for the remaining traversal; the closure excludes that edge from all new routes. Replan at the destination vertex after all same-time events. | **Proposed — approval required.** Avoids teleportation and contradicts no explicit rule. |
| DEC-011 | Disconnection/recovery | First reroute. If no route exists and a relevant temporary closure has a known expiry, wait in simulation time and retry; otherwise DNF. Apply identically to human and AI racers. | **Proposed — approval required.** Section 5.4 permits a documented wait/recovery policy. |
| DEC-012 | Fuel stop time | Any positive purchase up to 40 units costs 5.0 simulation seconds; buying zero costs 0. Purchases above 40 or tank headroom are rejected rather than silently clamped. | **Implemented for Stage 3.** Five seconds is the documented team default because the specification requires a fixed time but supplies no value. |
| DEC-013 | Resource discretization | Engine fuel remains a continuous non-negative value. Mandatory 0/1 Knapsack uses an integer scalar round-trip detour-time budget with default unit `0.1 second`; this budget never represents fuel or nitro. The optional refuelling DP is not implemented. If selected later, its fuel unit must be separately frozen. | **Implemented for Stage 3.** A budget `B` therefore creates `B+1` columns and directly controls DP state-space size. |
| DEC-014 | Fuel/nitro defaults | Fuel capacity 100; edge fuel is `fuelCost × (1 + 0.1 × (difficulty-1))`; purchase limit 40; nitro capacity 3; nitro speed 1.5x for 4 seconds; affected edge fraction uses 2x fuel. | **Implemented and frozen for current tests in Stage 3.** Any later tuning requires test/experiment regeneration. |
| DEC-015 | Nitro overlap | A racer cannot activate a second charge while nitro is active; pickup collection cannot exceed capacity. Unused active-window seconds carry across edge boundaries. | **Implemented for Stage 3.** Partial-edge fuel/time is proportional to the route fraction covered while boosted. |
| DEC-016 | Fixed simulation step | `1/60` simulation second, accumulated independently of render cadence; event processing uses explicit simulation timestamps. | **Proposed — approval required.** Required architecture, exact step unspecified. |
| DEC-017 | Same-time ordering | Event key is exactly `(triggerTime, priority, insertionSequence)`; process the complete timestamp batch before route recalculation. Expiry events receive deterministic priority and sequence values. | **Specified**, except expiry priority is **deferred** until the event model is designed. |
| DEC-018 | Overlapping effects | Store effects by event ID. Effective difficulty uses maximum active penalty and speed uses strictest cap. Removing one effect recomputes from remaining effects. | **Proposed — approval required.** Matches the specification example but is still a team choice. |
| DEC-019 | Track coordinates | Logical map canvas 1600x900, integer coordinates, scaled/letterboxed to the current window. Coordinates must also satisfy any claimed A* geometric bound. | **Proposed — approval required.** Track layouts themselves remain to be authored. |
| DEC-020 | Player controls | Mouse selects route/planner actions; keyboard: arrows/WASD for menu focus, Enter to confirm, Space for nitro, R to request replanning, Escape to pause/back. Movement remains engine-controlled along legal selected graph edges. | **Proposed — approval required.** Prevents free-form movement from violating the graph model. |
| DEC-021 | Deterministic ties | Graph neighbors are maintained by `(neighbor ID, edge ID)`; graph searches retain the first equal-cost predecessor, so lower deterministic discovery wins. Exact race-time and future greedy ties retain their stated ID policies. | **Graph-search portion implemented in Stage 2.** Later comparator/greedy portions remain pending. |
| DEC-022 | Alternative-path bound | DFS returns one deterministic main path plus at most 20 simple alternatives by default, with at most `|V|` vertices per path. Callers may request lower positive bounds; truncation is explicit. | **Implemented in Stage 2.** Enumeration remains exponential in the worst case. |
| DEC-023 | MST choice | Implement Prim using the project's custom binary heap. | **Proposed — approval required.** Either Prim or Kruskal is acceptable; Prim maximizes reuse of the assessed heap. |
| DEC-024 | Track-generation retries | Reject invalid candidates and retry with deterministic derived seeds up to 100 attempts; return an explicit validation failure after the limit. | **Proposed — approval required.** The specification requires a documented retry limit. |
| DEC-025 | Track data format | Versioned UTF-8 JSON per circuit with top-level metadata, vertices, edges, predefined opponent routes, and scheduled events. Validate types, IDs, ranges, references, and topology when loading. | **Proposed — approval required.** JSON is allowed by project guidance; schema details are deferred. |
| DEC-026 | Results/experiment formats | Versioned JSON for saved championship state; CSV for raw experiment measurements; PNG and PDF-safe images for offline charts. | **Proposed — approval required.** Uses only allowed standard-library serialization plus Matplotlib. |
| DEC-027 | Track identity/content | Author three distinct circuits, each satisfying every Section 4.1 invariant; names, coordinates, and layouts remain open. | **Deferred and approval required.** No track names or coordinates are specified. |
| DEC-028 | Opponent fixed routes | Circuit JSON supplies opponent 1's main route, opponent 1's fixed detour, and opponent 2's designated shortcut; validation confirms legality and checkpoint order. | **Proposed — approval required.** Makes Section 4.4 deterministic and data-driven. |
| DEC-029 | Championship missing fastest lap | Treat missing fastest-lap time as positive infinity in the shared comparator. | **Proposed — approval required.** Needed for DNF/no-valid-lap entries. |
| DEC-030 | Quick Sort variant | Deterministic median-of-three pivot with three-way partition; report O(n²) worst case. | **Proposed — approval required.** Section 5.5 requires the choice to be stated. |
| DEC-031 | Zero-cost greedy items | Include zero-cost positive-benefit items first by ID; ignore all zero-benefit items (including zero-cost/zero-benefit); reject negative costs/benefits. Equal positive-cost ratios use exact cross-products then lower item ID. | **Implemented and tested in Stage 3.** Greedy remains a feasible heuristic, not an optimality claim. |
| DEC-032 | Experiment repetitions | One untimed warm-up and at least five measured repetitions for each instance; publish each raw run and report mean plus median and standard deviation when useful. | **Proposed — approval required.** Five is recommended, not mandatory. |
| DEC-033 | Packaging target | Build with PyInstaller on the submission platform and test the generated executable on that platform. Never claim cross-machine success without testing. | **Proposed — approval required** for the actual target OS. |
| DEC-034 | Text transcription encoding | The Markdown contains mojibake such as `Â`, `â`, and `ï‚·`; mathematical intent is generally recoverable from surrounding prose (multiplication signs, subscripts, inequalities). Do not modify the source transcription. | **Unresolved transcription ambiguity.** Consult `Project.pdf` only if a later formula cannot be resolved from Markdown context. |
| DEC-035 | Deadline/submission identities | Deadline and ZIP pattern are transcribed, but actual group members, registration numbers, section, submission account, and any official late policy are not project facts available here. | **Unresolved external information; user input required before final delivery.** |
| DEC-036 | Checkpoint pass/credit policy | A route may physically pass a later checkpoint, but `advance_checkpoint_progress` credits only the current next checkpoint. The later checkpoint must be visited again after earlier checkpoints. Planner legs target remaining checkpoints in strictly increasing order and then the Finish/Start lap boundary; the future race engine must call the same policy on arrivals. | **Implemented in Stage 2.** This follows the Stage 2 prompt and fixes planner/engine agreement. |
| DEC-037 | Pickup feasibility model | Gameplay pickup items use conservative current-vertex-to-pickup-and-back detours. The scalar item cost is the round-trip time rounded up in 0.1-second units. Detours touching a remaining checkpoint/lap boundary are rejected. After selection, fuel and nitro capacity are checked as separate physical constraints; an infeasible selection is explicitly rejected. | **Implemented for Stage 3.** This avoids pretending a one-dimensional Knapsack budget handles multiple physical resources. |

## Approval gate

The Stage 2 prompt authorized implementation of graph/routing behavior, so the
Stage 2 rows above now describe the code defaults. Unrelated proposed decisions
remain unapproved. Before experiments, all numeric cost references, weights,
restriction factors, and later comparator decisions must be explicitly frozen;
subsequent changes require new result datasets.

