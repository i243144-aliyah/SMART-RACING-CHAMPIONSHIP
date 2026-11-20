# Smart Racing Championship

Smart Racing Championship is a Python 3.12, Pygame-based university Design
and Analysis of Algorithms project. This repository is currently at **Stage
6**: the requirements/architecture foundation, graph and route models, BFS,
DFS, Dijkstra, A*, 0/1 Knapsack, greedy selection, Kruskal MST, constrained
backtracking, checkpoint-aware routing, fuel/nitro rules, deterministic event
handling, three validated predefined circuits, a deterministic four-racer
headless simulation, championship scoring, manual Merge/Quick/Heap Sort,
heap-based top-k standings, and a minimal clean-quit window are present.
Experiments and the five-screen GUI are intentionally not implemented yet.

## Requirements

- Python 3.12
- Dependencies listed in `requirements.txt`

On Windows PowerShell, create and use an isolated environment:

```powershell
python3.12 -m venv .venv312
.\.venv312\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If `python3.12` is not on `PATH`, substitute the local Python 3.12 executable.

## Run

```powershell
python main.py
```

Close the window using its close button. The current screen is only a launch
shell; it is not evidence that full gameplay is implemented.

## Test

```powershell
python -m pytest
```

The GUI smoke test uses SDL's dummy video driver and exercises the same
initialization, one-frame render, and cleanup path as a normal launch. For a
manual display check, run `python main.py`, confirm that a 960x540 window with
the project title appears, and close it using the window close button.

## Repository layout

- `algorithms/`: pure assessed algorithms, including all twelve mandatory families
- `models/`: authoritative graph, racer, event, race, and championship records
- `engine/`: deterministic rendering-independent simulation and championship rules
- `generation/`: MST-backed predefined construction, backtracking placement, validation
- `ui/`: Pygame screens, rendering, and input
- `data/tracks/`: validated circuit data
- `experiments/`: reproducible benchmarks and chart generation
- `tests/`: unit, edge-case, and integration tests
- `docs/`: architecture, decisions, traceability, and progress

The authoritative requirements are in `PROJECT_REQUIREMENTS.md`. See
`docs/REQUIREMENTS.md` for traceability and `docs/DECISIONS.md` for choices
that must be frozen before later implementation and experiments.
