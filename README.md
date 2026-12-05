# Smart Racing Championship

Smart Racing Championship is a Python 3.12, Pygame-based 2D racing game built for
the Design and Analysis of Algorithms course. It runs three circuits as road graphs
with 10 ordered checkpoints and 2 shortcuts each, one human racer and three
deterministic opponents, fuel and nitro, dynamic road events, and a three-race
championship. All 12 mandatory algorithms (BFS, DFS, Dijkstra, A*, 0/1 Knapsack DP,
greedy, backtracking, Kruskal MST, binary heap, Merge Sort, Quick Sort, Heap Sort)
are hand-written and used in the game. The game has five screens (Main Menu, Track
Explorer, Racing Screen, Algorithm Lab, Championship Dashboard) and five
reproducible experiments with raw results.

## Team

| Name | Registration number |
|---|---|
| Momna Khan | 24I-3119 |
| Aliyah Ashraf | 24I-3144 |
| Aimen Tasneem | 24I-3036 |


## Third-party libraries and assets

pygame-ce, pytest, Matplotlib and PyInstaller (see `requirements.txt`), and the
Titillium Web font under the SIL Open Font License (`ui/assets/fonts/OFL.txt`).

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

Use Tab/up/down and Enter/Space for button navigation, or use the mouse. The
Main Menu provides Quick Race, Championship, Algorithm Lab, Dashboard, and
Instructions/Settings. In a race use N for nitro, R to replan, F to refuel,
P to pause, and the displayed number keys/click targets for route choices.

## Test

```powershell
python -m pytest
```

## Experiments

```powershell
.venv312\Scripts\python.exe -m experiments.run_all --profile standard --output experiments/results/latest
```

The runner uses a fixed seed, one untimed warm-up, five measured runs, separate
correctness checks, and exports raw CSV, statistical summaries, environment
metadata, per-study reports, and offline PNG charts. See
`experiments/README.md` for timing boundaries and the smaller smoke profile.

## Package and verify

From the activated Python 3.12 environment:

```powershell
python -m PyInstaller --noconfirm --clean --onefile --name SmartRacingChampionship --add-data "ui\assets;ui\assets" main.py
.\dist\SmartRacingChampionship.exe --headless-smoke
```

The smoke mode initializes the same five-screen application using SDL's dummy
video driver, draws one frame, and exits cleanly. This verifies the executable
on the build machine only; it is not a cross-machine compatibility claim.

Automated UI tests use SDL's dummy video driver and exercise all five screens,
navigation, a complete race, dynamic effects, Lab traces, and standings. They
do not prove visual usability. For real-display verification, follow
`docs/MANUAL_PLAYTEST.md`; its boxes remain unchecked until actually observed.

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
that govern implemented behavior and reproducibility.
