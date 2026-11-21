"""Final mandatory-integration regressions for the Stage 9 audit."""

from __future__ import annotations

from algorithms.bfs import bfs
from algorithms.dfs import analyze_dfs
from algorithms.dp import knapsack_01
from algorithms.greedy import greedy_select
from algorithms.mst import kruskal_mst
from algorithms.shortest_paths import a_star, dijkstra
from algorithms.sorting import heap_sort, merge_sort, quick_sort
from data.tracks import load_predefined_circuits
from engine.championship import Championship
from engine.events import EventQueue
from engine.race import RaceEngine
from engine.routing import plan_checkpoint_route
from generation.backtracking import place_roles
from generation.validator import validate_circuit
from models.costs import CostModel, CostPreset
from models.race import RaceConfig, StrategyType
from ui.lab import LAB_ALGORITHMS
from ui.screens import ScreenID


def _run_full_championship() -> tuple[tuple[object, ...], tuple[object, ...]]:
    championship = Championship(expected_races=3)
    snapshots = []
    for circuit in load_predefined_circuits():
        snapshot = RaceEngine(
            circuit,
            RaceConfig(laps=2, fixed_dt=0.1, time_limit=180),
        ).run_until_complete()
        snapshots.append(snapshot)
        championship.record_snapshot(snapshot)
    return tuple(snapshots), championship.standings().items


def test_final_circuit_inventory_presets_and_optimal_routes() -> None:
    circuits = load_predefined_circuits()
    assert len(circuits) == 3
    assert len({circuit.name for circuit in circuits}) == 3
    circuits_with_preset_route_change = 0

    for circuit in circuits:
        report = validate_circuit(circuit)
        assert report.valid, report.errors
        assert report.checkpoint_count >= 10
        assert report.shortcut_count >= 2
        checkpoints = tuple(vertex.id for vertex in circuit.graph.checkpoints())
        routes = []
        for preset in CostPreset:
            model = CostModel.from_preset(preset)
            dijkstra_plan = plan_checkpoint_route(
                circuit.graph,
                circuit.start_vertex_id,
                checkpoints,
                circuit.finish_vertex_id,
                model,
                algorithm="dijkstra",
            )
            astar_plan = plan_checkpoint_route(
                circuit.graph,
                circuit.start_vertex_id,
                checkpoints,
                circuit.finish_vertex_id,
                model,
                algorithm="astar",
            )
            assert dijkstra_plan.found and astar_plan.found
            assert abs(dijkstra_plan.scalar_cost - astar_plan.scalar_cost) <= 1e-9
            routes.append(dijkstra_plan.edge_ids)
        if len(set(routes)) > 1:
            circuits_with_preset_route_change += 1

    assert circuits_with_preset_route_change >= 1


def test_final_five_screens_and_twelve_shared_algorithm_families() -> None:
    assert len(tuple(ScreenID)) == 5
    expected = (
        bfs,
        analyze_dfs,
        dijkstra,
        a_star,
        knapsack_01,
        greedy_select,
        place_roles,
        kruskal_mst,
        EventQueue,
        merge_sort,
        quick_sort,
        heap_sort,
    )
    assert len(LAB_ALGORITHMS) == 12
    assert tuple(entry.implementation for entry in LAB_ALGORITHMS) == expected


def test_final_full_headless_championship_replays_identically() -> None:
    first_snapshots, first_standings = _run_full_championship()
    second_snapshots, second_standings = _run_full_championship()

    assert first_snapshots == second_snapshots
    assert first_standings == second_standings
    assert len(first_standings) == 4
    assert all(snapshot.complete for snapshot in first_snapshots)
    assert all(len(snapshot.racers) == 4 for snapshot in first_snapshots)
    assert all(
        tuple(racer.strategy for racer in snapshot.racers)
        == (
            StrategyType.HUMAN,
            StrategyType.FIXED_MAIN,
            StrategyType.SHORTCUT_FIRST,
            StrategyType.MINIMUM_DISTANCE,
        )
        for snapshot in first_snapshots
    )
