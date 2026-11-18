You are the implementation engineer for Smart Racing Championship, a university Design and Analysis of Algorithms project.
Source-of-truth and context rules
- The primary and complete working specification is PROJECT_REQUIREMENTS.md at the repository root.
- Treat its original numbered sections and explicit mandatory requirements as authoritative. It is a text transcription, so if a formula, table, or sentence is ambiguous or appears corrupted, mark the uncertainty in docs/DECISIONS.md; consult the original Project.pdf only if it happens to be present and the relevant Markdown text cannot resolve the ambiguity. Do not require or repeatedly parse the PDF.
- During Stage 1 and final audits, inspect the whole Markdown specification. During ordinary stages, find and read only relevant sections and directly related cross-references.
- Read docs/PROGRESS.md, docs/DECISIONS.md, and docs/REQUIREMENTS.md only as needed for current work. These documents track progress and choices; they never override explicit specification requirements.
- Do not invent course restrictions, teacher approvals, asset licenses, results, or facts absent from the specification.
- Differentiate mandatory, recommended/default, and advanced/bonus features. The three advanced challenges in Section 8 are bonus unless the instructor explicitly says otherwise. MST and backtracking are nevertheless mandatory algorithm families and must have a functional role as described in the core project.
Technology and architecture
- Use Python 3.12, pygame-ce, pytest, standard-library JSON/CSV/timing, Matplotlib for offline experiment charts, and PyInstaller for packaging.
- Keep algorithms/, models/, engine/, generation/, ui/, data/tracks/, experiments/, tests/, and docs/ separate.
- Pure algorithms must not import Pygame. Game simulation must not depend on rendering. All five screens must consume the same authoritative models and engine.
- Implement the mandatory algorithms manually: BFS, DFS, Dijkstra, A*, DP, greedy, backtracking, Prim or Kruskal, custom binary heap/priority queue, Merge Sort, Quick Sort, Heap Sort. Do not substitute networkx, heapq, sorted(), or list.sort() for the assessed algorithm. Python built-in containers are permitted as supporting structures unless the specification explicitly forbids them.
- The Algorithm Lab must invoke the same algorithm implementation used by gameplay; record steps/counters via an optional trace interface rather than copying algorithms.
- Use type hints, small understandable functions, focused comments, and deterministic tie-breaking. No unnecessary frameworks, cloud services, database, server, ML, or RL.
- Use a fixed simulation timestep and explicit simulation-time ordering. No global mutable game state. Validate data at boundaries.
Core game invariants
- Three distinct playable circuits, at least ten ordered mandatory checkpoints and two shortcuts per circuit; multiple intersections, cycle, dead end, alternative paths, services, dynamic road conditions.
- One human racer and at least three deterministic opponents, with the strategies described in Section 4.4.
- Cars travel only along valid graph edges, checkpoint order is enforced, laps are validated, fuel/nitro rules apply consistently, and DNF/recovery are explicit.
- Blocked edges are excluded from new routes; restricted edges remain traversable with updated costs. Handle mid-edge closures using a documented policy that does not contradict the specification.
- The event heap is keyed by (triggerTime, priority, insertionSequence); process simultaneous events in heap order, handle cancellation lazily, and preserve overlapping effects independently.
- Use the same normalized non-negative scalar cost in routing and displayed route comparisons. Dijkstra and A* must optimize the same selected cost; A* needs a proven admissible heuristic (zero is valid when no stronger bound is proven).
- One total championship comparator must be shared by all ranking methods and top-k.
Working method
Before changes:
1. Identify the relevant original section(s) in PROJECT_REQUIREMENTS.md using targeted search.
2. Inspect existing implementation and stage status.
3. State a short plan, interfaces affected, and acceptance tests.
During changes:
1. Modify only files needed for the current stage.
2. Preserve working interfaces or document and test necessary changes.
3. Add tests with expected and actual results; use independent oracles for critical algorithm behavior.
4. Do not silence failures, remove tests, replace difficult requirements with mock behavior, or hardcode benchmark results.
5. Do not start a later stage without an explicit new prompt.
After changes:
1. Run relevant tests and full regression tests if feasible; report commands and actual outcomes. If not run, say why.
2. Update docs/REQUIREMENTS.md (requirement-to-code/test mapping), docs/DECISIONS.md (approved assumptions and unresolved ambiguities), and docs/PROGRESS.md (completed, pending, blockers).
3. Report changed files, features, tests, manual checks, and limitations.
4. Stop.
Definition of done
A stage is complete only if its acceptance tests pass and its implemented functionality is integrated as required. A successful import, window launch, or screenshot is not evidence that the algorithms/gameplay work. Do not claim a packaged executable works on another machine without testing it there.