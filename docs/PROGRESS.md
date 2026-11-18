# Project Progress

## Current stage

Stage 3 — DP, greedy, fuel, and nitro.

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

## Pending by design

- Generation/MST/backtracking, event scheduling integration, sorting/top-k,
  full racer/opponent simulation, three circuit datasets, five full screens,
  experiments, report, packaging, and final deliverables belong to later
  explicitly requested stages.
- The recommended refuelling DP extension was not selected; mandatory DP is
  fulfilled by the integrated 0/1 Knapsack implementation.
- Real circuit-specific normalization references and numeric cost choices must
  be frozen before experiments; Stage 2 uses the documented defaults.
- Route results expose authoritative metrics/costs, but visual route comparison
  remains a later UI stage.

## Blockers

- No Stage 3 blocker. Later stages remain gated on a new prompt and the
  remaining approval-required choices in `docs/DECISIONS.md`.
