"""Headless fixed-step race integration and deterministic replay tests."""

from __future__ import annotations

from dataclasses import replace

import pytest

from data.tracks import load_predefined_circuits
from engine.race import RaceEngine
from models.circuit import Circuit
from models.events import Event, EventType
from models.graph import Edge, EdgeStatus, TrackGraph, Vertex, VertexType
from models.race import RaceCommandType, RaceConfig, StrategyType


def _two_vertex_circuit(
    *,
    outward_time: float = 2.0,
    outward_fuel: float = 1.0,
    events: tuple[Event, ...] = (),
) -> Circuit:
    graph = TrackGraph()
    graph.add_vertex(Vertex(0, 0, 0, VertexType.START))
    graph.add_vertex(Vertex(1, 10, 0, VertexType.FINISH))
    graph.add_edge(Edge(0, 0, 1, 10, outward_time, outward_fuel, 1, directed=True))
    graph.add_edge(Edge(1, 1, 0, 10, 1, 1, 1, directed=True))
    return Circuit("Tiny", graph, 0, 1, events, (0,), 1, 1)


def _station_circuit() -> Circuit:
    graph = TrackGraph()
    graph.add_vertex(Vertex(0, 0, 0, VertexType.START))
    graph.add_vertex(Vertex(1, 5, 0, VertexType.FUEL_STATION))
    graph.add_vertex(Vertex(2, 10, 0, VertexType.FINISH))
    graph.add_edge(Edge(0, 0, 1, 5, 1, 1, 1, directed=True))
    graph.add_edge(Edge(1, 1, 2, 5, 1, 1, 1, directed=True))
    graph.add_edge(Edge(2, 2, 0, 10, 1, 1, 1, directed=True))
    return Circuit("Station", graph, 0, 2, (), (0, 1), 2, 1)


def _route_choice_circuit() -> Circuit:
    graph = TrackGraph()
    graph.add_vertex(Vertex(0, 0, 0, VertexType.START))
    graph.add_vertex(Vertex(1, 5, 5, VertexType.INTERSECTION))
    graph.add_vertex(Vertex(2, 10, 0, VertexType.FINISH))
    graph.add_edge(Edge(0, 0, 2, 1, 100, 1, 5, obstacle_penalty=5))
    graph.add_edge(Edge(1, 0, 1, 10, 1, 1, 1))
    graph.add_edge(Edge(2, 1, 2, 10, 1, 1, 1))
    graph.add_edge(Edge(3, 2, 0, 10, 1, 1, 1, directed=True))
    return Circuit("Choice", graph, 0, 2, (), (1, 2), 3, 1)


def _event_boundary_circuit(event: Event) -> Circuit:
    graph = TrackGraph()
    graph.add_vertex(Vertex(0, 0, 0, VertexType.START))
    graph.add_vertex(Vertex(1, 5, 0, VertexType.INTERSECTION))
    graph.add_vertex(Vertex(2, 10, 0, VertexType.FINISH))
    graph.add_edge(Edge(0, 0, 1, 5, 0.5, 1, 1, directed=True))
    graph.add_edge(Edge(1, 1, 2, 5, 0.25, 1, 1, directed=True))
    graph.add_edge(Edge(2, 2, 0, 10, 0.25, 1, 1, directed=True))
    return Circuit("Boundary", graph, 0, 2, (event,), (0, 1), 2, 1)


def _two_station_circuit(
    *, near_fuel: float = 30.0, near_distance: float = 3.0
) -> Circuit:
    graph = TrackGraph()
    graph.add_vertex(Vertex(0, 0, 0, VertexType.START))
    graph.add_vertex(Vertex(1, 3, 1, VertexType.FUEL_STATION))
    graph.add_vertex(Vertex(2, 3, -1, VertexType.FUEL_STATION))
    graph.add_vertex(Vertex(3, 10, 0, VertexType.FINISH))
    graph.add_edge(
        Edge(0, 0, 1, near_distance, 1, near_fuel, 1, directed=True)
    )
    graph.add_edge(Edge(1, 1, 3, 7, 1, 1, 1, directed=True))
    graph.add_edge(Edge(2, 0, 2, 4, 1, 1, 1, directed=True))
    graph.add_edge(Edge(3, 2, 3, 6, 1, 1, 1, directed=True))
    graph.add_edge(Edge(4, 3, 0, 10, 1, 1, 1, directed=True))
    return Circuit(
        "Two stations",
        graph,
        0,
        3,
        (),
        (2, 3, 4),
        4,
        1,
        opponent_main_route=(0, 1),
        opponent_return_route=(4,),
        opponent_fixed_detour=(4,),
    )


def test_full_four_racer_two_lap_race_and_frame_independent_replay() -> None:
    circuit = load_predefined_circuits()[0]
    config = RaceConfig(laps=2, fixed_dt=0.1, time_limit=180)
    one_frame = RaceEngine(circuit, config)
    chunked = RaceEngine(circuit, config)

    first = one_frame.advance(180.0)
    for _ in range(600):
        if chunked.complete:
            break
        second = chunked.advance(0.3)

    assert first == second
    assert first.complete is True
    assert len(first.racers) == 4
    assert all(racer.finished and not racer.dnf for racer in first.racers)
    assert all(racer.lap == 2 for racer in first.racers)
    assert tuple(racer.strategy for racer in first.racers) == (
        StrategyType.HUMAN,
        StrategyType.FIXED_MAIN,
        StrategyType.SHORTCUT_FIRST,
        StrategyType.MINIMUM_DISTANCE,
    )
    assert first.finish_order == (0, 1, 3, 2)
    assert first.racers[0].finish_time == first.racers[1].finish_time
    assert first.racers[1].finish_time == first.racers[3].finish_time
    assert (15.0, (2, 3, 5)) in first.event_batches


def test_all_predefined_circuits_complete_three_laps_headlessly() -> None:
    for circuit in load_predefined_circuits():
        result = RaceEngine(
            circuit,
            RaceConfig(laps=3, fixed_dt=0.1, time_limit=240),
        ).run_until_complete()

        assert result.complete is True
        assert len(result.finish_order) == 4
        assert all(racer.finished and racer.lap == 3 for racer in result.racers)


def test_human_route_cannot_credit_skipped_checkpoints_out_of_order() -> None:
    circuit = load_predefined_circuits()[0]
    engine = RaceEngine(
        circuit,
        RaceConfig(laps=2, fixed_dt=0.1, time_limit=180, auto_route_human=False),
    )
    engine.submit_command(
        0,
        RaceCommandType.SET_ROUTE,
        trigger_time=0,
        edge_ids=(0, 1, 101),
    )

    engine.advance(12.0)
    player = engine.racer(0)

    assert player.current_vertex_id == 6
    assert player.current_edge_id is None
    assert player.next_checkpoint_index == 2
    assert player.lap == 0
    assert player.waiting_for_route is True


def test_mid_edge_closure_does_not_teleport_and_racer_recovers() -> None:
    event = Event(
        1,
        EventType.ROAD_BLOCKAGE,
        0.5,
        0,
        0,
        duration=1.0,
        enabled=True,
    )
    engine = RaceEngine(
        _two_vertex_circuit(outward_time=2.0, events=(event,)),
        RaceConfig(laps=2, fixed_dt=0.1, time_limit=30),
    )

    engine.advance(1.0)
    player = engine.racer(0)
    assert engine.graph.edge(0).status.value == "Blocked"
    assert player.current_edge_id == 0
    assert 0 < player.edge_progress < 1

    result = engine.run_until_complete()
    assert result.complete is True
    assert all(racer.finished for racer in result.racers)


def test_same_time_command_precedes_closure_but_cannot_bypass_it() -> None:
    event = Event(
        1,
        EventType.ROAD_BLOCKAGE,
        0,
        0,
        0,
        duration=1.0,
        enabled=True,
    )
    engine = RaceEngine(
        _two_vertex_circuit(events=(event,)),
        RaceConfig(laps=2, fixed_dt=0.1, time_limit=30, auto_route_human=False),
    )
    engine.submit_command(0, RaceCommandType.SET_ROUTE, trigger_time=0, edge_ids=(0,))

    engine.step_ticks(1)
    player = engine.racer(0)

    assert engine.graph.edge(0).status.value == "Blocked"
    assert player.current_vertex_id == 0
    assert player.current_edge_id is None
    assert player.selected_route == ()
    assert player.waiting_for_route is True


def test_blocked_start_waits_for_expiry_then_recovers() -> None:
    event = Event(
        1,
        EventType.ROAD_BLOCKAGE,
        0,
        0,
        0,
        duration=1.0,
        enabled=True,
    )
    engine = RaceEngine(
        _two_vertex_circuit(events=(event,)),
        RaceConfig(laps=2, fixed_dt=0.1, time_limit=30),
    )

    engine.step_ticks(1)
    assert all(racer.waiting_for_route for racer in engine.racers)
    result = engine.run_until_complete()

    assert result.complete is True
    assert all(racer.finished for racer in result.racers)


def test_nitro_expires_in_simulation_time_while_waiting() -> None:
    event = Event(
        1,
        EventType.ROAD_BLOCKAGE,
        0,
        0,
        0,
        duration=10.0,
        enabled=True,
    )
    engine = RaceEngine(
        _two_vertex_circuit(events=(event,)),
        RaceConfig(laps=2, fixed_dt=0.1, time_limit=30),
    )
    engine.submit_command(0, RaceCommandType.ACTIVATE_NITRO, trigger_time=0)

    engine.advance(4.1)

    assert engine.racer(0).waiting_for_route is True
    assert engine.racer(0).nitro_seconds_remaining == 0


def test_shortcut_first_opponent_falls_back_when_designated_shortcut_closes() -> None:
    circuit = load_predefined_circuits()[0]
    events = tuple(
        replace(event, trigger_time=0.0, duration=100.0, enabled=False)
        if event.type is EventType.SHORTCUT_TOGGLE
        else event
        for event in circuit.initial_events
    )
    engine = RaceEngine(
        replace(circuit, initial_events=events),
        RaceConfig(laps=2, fixed_dt=0.1, time_limit=180),
    )

    engine.step_ticks(1)
    shortcut_opponent = engine.racer(2)

    assert engine.graph.edge(101).status.value == "Blocked"
    assert 101 not in shortcut_opponent.selected_route
    result = engine.run_until_complete()
    assert result.racers[2].finished is True


def test_opponent_strategies_choose_shortcut_and_minimum_distance() -> None:
    harbor = RaceEngine(
        load_predefined_circuits()[0],
        RaceConfig(laps=2, fixed_dt=0.1, time_limit=180),
    )
    harbor.step_ticks(1)
    assert 101 in harbor.racer(2).selected_route

    choice = RaceEngine(
        _route_choice_circuit(),
        RaceConfig(laps=2, fixed_dt=0.1, time_limit=60),
    )
    choice.step_ticks(1)

    assert choice.racer(1).current_edge_id == 1
    assert choice.racer(3).current_edge_id == 0


def test_opponents_refuel_below_quarter_tank_and_human_uses_command() -> None:
    engine = RaceEngine(
        _station_circuit(),
        RaceConfig(laps=2, fixed_dt=0.1, time_limit=60, auto_route_human=True),
    )
    for racer in engine.racers:
        racer.fuel = 20.0

    engine.advance(1.0)
    assert engine.racer(0).current_vertex_id == 1
    engine.submit_command(0, RaceCommandType.REFUEL, fuel_amount=40.0)
    engine.step_ticks(1)

    assert engine.racer(0).fuel == 59.0
    assert engine.racer(0).stop_time_remaining > 4.0
    for racer_id in (1, 2, 3):
        opponent = engine.racer(racer_id)
        assert opponent.fuel == 59.0
        assert opponent.stop_time_remaining > 4.0


def test_nitro_command_applies_partial_edge_speed_and_fuel_effect() -> None:
    engine = RaceEngine(
        _two_vertex_circuit(outward_time=10.0, outward_fuel=10.0),
        RaceConfig(laps=2, fixed_dt=0.1, time_limit=60),
    )
    engine.submit_command(0, RaceCommandType.ACTIVATE_NITRO, trigger_time=0)

    engine.advance(8.1)
    player = engine.racer(0)
    fixed_opponent = engine.racer(1)

    assert player.lap == 1
    assert fixed_opponent.lap == 0
    assert player.nitro_charges == 0
    assert player.nitro_seconds_remaining == 0
    assert abs(player.fuel - 83.0) < 1e-9


def test_insufficient_fuel_produces_explicit_dnf() -> None:
    engine = RaceEngine(
        _two_vertex_circuit(outward_fuel=101.0),
        RaceConfig(laps=2, fixed_dt=0.1, time_limit=30),
    )

    result = engine.step_ticks(1)

    assert result.complete is True
    assert result.finish_order == ()
    assert all(racer.dnf for racer in result.racers)
    assert all(
        racer.dnf_reason == "insufficient fuel for next edge"
        for racer in result.racers
    )


def test_non_grid_event_is_applied_before_same_time_arrival_replans() -> None:
    event = Event(
        1,
        EventType.ROAD_BLOCKAGE,
        0.5,
        0,
        1,
        duration=1.0,
        enabled=True,
    )
    engine = RaceEngine(
        _event_boundary_circuit(event),
        RaceConfig(laps=2, fixed_dt=1.0, time_limit=10),
    )

    engine.step_ticks(1)

    assert engine.graph.edge(1).status.value == "Blocked"
    assert all(racer.current_vertex_id == 1 for racer in engine.racers)
    assert all(racer.current_edge_id is None for racer in engine.racers)
    assert all(racer.waiting_for_route for racer in engine.racers)


def test_time_limit_is_an_exact_boundary_not_end_of_tick_grace() -> None:
    engine = RaceEngine(
        _two_vertex_circuit(outward_time=0.25),
        RaceConfig(laps=2, fixed_dt=1.0, time_limit=0.5),
    )

    result = engine.step_ticks(1)

    assert result.simulation_time == 0.5
    assert result.finish_order == ()
    assert all(racer.dnf for racer in result.racers)
    assert all(racer.dnf_reason == "race time limit expired" for racer in result.racers)


def test_fastest_lap_excludes_between_lap_finish_to_start_transfer() -> None:
    result = RaceEngine(
        _two_vertex_circuit(outward_time=2.0),
        RaceConfig(laps=2, fixed_dt=0.1, time_limit=30),
    ).run_until_complete()

    assert all(racer.finish_time == pytest.approx(5.0) for racer in result.racers)
    assert all(racer.fastest_lap == pytest.approx(2.0) for racer in result.racers)


def test_human_waits_at_active_station_for_refuel_command() -> None:
    engine = RaceEngine(
        _station_circuit(),
        RaceConfig(laps=2, fixed_dt=0.1, time_limit=30),
    )
    engine.racer(0).fuel = 1.5

    engine.advance(1.1)
    player = engine.racer(0)
    assert player.current_vertex_id == 1
    assert player.waiting_for_route is True
    assert player.dnf is False
    assert player.last_command_error == "refuel required before next edge"

    engine.submit_command(0, RaceCommandType.REFUEL, fuel_amount=1.0)
    engine.step_ticks(1)
    assert player.dnf is False
    assert player.stop_time_remaining > 0


def test_opponents_ignore_unreachable_station_and_use_feasible_one() -> None:
    engine = RaceEngine(
        _two_station_circuit(),
        RaceConfig(laps=2, fixed_dt=0.1, time_limit=30),
    )
    for racer in engine.racers[1:]:
        racer.fuel = 20.0

    engine.step_ticks(1)

    for racer in engine.racers[1:]:
        assert racer.dnf is False
        assert racer.current_edge_id == 2


def test_opponent_station_ties_follow_each_documented_strategy() -> None:
    engine = RaceEngine(
        _two_station_circuit(near_fuel=1.0, near_distance=10.0),
        RaceConfig(laps=2, fixed_dt=0.1, time_limit=30),
    )
    for racer in engine.racers[1:]:
        racer.fuel = 20.0

    engine.step_ticks(1)

    # Fixed/shortcut-first use the first eligible station (vertex ID order),
    # while minimum-distance selects the nearest fuel-feasible station.
    assert engine.racer(1).current_edge_id == 0
    assert engine.racer(2).current_edge_id == 0
    assert engine.racer(3).current_edge_id == 2


def test_unrelated_future_event_does_not_prevent_immediate_dnf() -> None:
    event = Event(1, EventType.OIL_SPILL, 10, 2, 0, magnitude=1)
    circuit = _two_vertex_circuit(events=(event,))
    circuit.graph.set_edge_status(0, EdgeStatus.BLOCKED)
    engine = RaceEngine(circuit, RaceConfig(laps=2, fixed_dt=0.1, time_limit=20))

    result = engine.step_ticks(1)

    assert result.complete is True
    assert all(racer.dnf for racer in result.racers)
    assert all(
        racer.dnf_reason == "no legal route and no pending recovery event"
        for racer in result.racers
    )


def test_fixed_opponent_uses_precomputed_detour_when_main_return_is_blocked() -> None:
    circuit = load_predefined_circuits()[0]
    assert circuit.opponent_fixed_detour
    engine = RaceEngine(circuit, RaceConfig(laps=2, fixed_dt=0.1, time_limit=180))
    fixed = engine.racer(1)
    fixed.current_vertex_id = circuit.finish_vertex_id
    fixed.returning_to_start = True
    engine.graph.set_edge_status(100, EdgeStatus.BLOCKED)

    route = engine._choose_route(fixed)

    assert route == circuit.opponent_fixed_detour
    assert route != circuit.opponent_return_route

