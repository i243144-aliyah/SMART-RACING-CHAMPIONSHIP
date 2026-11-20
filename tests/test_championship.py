"""Stage 6 scoring, shared-comparator sorting, top-k, and integration tests."""

from __future__ import annotations

from functools import cmp_to_key
from random import Random

import pytest

from algorithms.sorting import heap_sort, merge_sort, quick_sort
from algorithms.top_k import top_k
from data.tracks import load_predefined_circuits
from engine.championship import (
    POSITION_POINTS,
    Championship,
    compare_championship_standings,
    performances_from_snapshot,
    score_race,
)
from engine.race import RaceEngine
from models.championship import ChampionshipStanding, RacePerformance
from models.race import RaceConfig


SORTERS = (merge_sort, quick_sort, heap_sort)


def _standing(
    racer_id: int,
    *,
    points: int = 10,
    wins: int = 1,
    positions: int = 10,
    fastest: float | None = 50.0,
) -> ChampionshipStanding:
    return ChampionshipStanding(
        racer_id=racer_id,
        racer_name=f"Racer {racer_id}",
        points=points,
        wins=wins,
        sum_finish_positions=positions,
        best_fastest_lap=fastest,
        races_entered=3,
    )


def _performance(
    racer_id: int,
    finish_time: float | None,
    *,
    laps: int = 2,
    checkpoints: int = 10,
    elapsed: float | None = None,
    fastest: float | None = None,
) -> RacePerformance:
    return RacePerformance(
        racer_id=racer_id,
        racer_name=f"Racer {racer_id}",
        finished=finish_time is not None,
        laps_completed=laps,
        checkpoints_completed=checkpoints,
        elapsed_time=(
            float(finish_time)
            if elapsed is None and finish_time is not None
            else 100.0 if elapsed is None else elapsed
        ),
        finish_time=finish_time,
        fastest_lap=fastest,
    )


def _oracle(
    records: list[ChampionshipStanding],
) -> tuple[ChampionshipStanding, ...]:
    return tuple(sorted(records, key=cmp_to_key(compare_championship_standings)))


def test_complete_points_table_and_finish_tie_order() -> None:
    performances = [
        _performance(racer_id, 20.0 if racer_id in {0, 1} else 20.0 + racer_id)
        for racer_id in range(12)
    ]

    scored = score_race(tuple(reversed(performances)))

    assert tuple(award.performance.racer_id for award in scored.awards[:2]) == (0, 1)
    assert tuple(award.points for award in scored.awards) == (*POSITION_POINTS, 0, 0)
    assert tuple(award.ordered_position for award in scored.awards) == tuple(
        range(1, 13)
    )


def test_unfinished_order_zero_points_and_position_contribution_policy() -> None:
    scored = score_race(
        (
            _performance(0, 50.0),
            _performance(1, None, laps=1, checkpoints=7, elapsed=90),
            _performance(2, None, laps=1, checkpoints=8, elapsed=100),
            _performance(3, None, laps=1, checkpoints=8, elapsed=80),
            _performance(4, None, laps=1, checkpoints=8, elapsed=80),
        )
    )

    assert tuple(award.performance.racer_id for award in scored.awards) == (0, 3, 4, 2, 1)
    assert scored.awards[0].points == 25
    assert all(award.points == 0 for award in scored.awards[1:])
    assert all(award.finish_position_contribution == 6 for award in scored.awards[1:])


def test_total_comparator_exercises_every_tie_break_and_missing_lap_policy() -> None:
    records = [
        _standing(9, points=99),
        _standing(8, points=100, wins=0),
        _standing(7, points=100, wins=1, positions=11),
        _standing(6, points=100, wins=1, positions=10, fastest=None),
        _standing(5, points=100, wins=1, positions=10, fastest=51),
        _standing(4, points=100, wins=1, positions=10, fastest=50),
        _standing(3, points=100, wins=1, positions=10, fastest=50),
    ]

    assert tuple(record.racer_id for record in _oracle(records)) == (3, 4, 5, 6, 7, 8, 9)
    assert compare_championship_standings(_standing(1), _standing(1)) == 0


@pytest.mark.parametrize("case", ("random", "sorted", "reverse", "duplicates"))
def test_all_manual_sorts_match_independent_oracle(case: str) -> None:
    random = Random(4815)
    records = [
        _standing(
            racer_id,
            points=random.randrange(0, 5) * 10,
            wins=random.randrange(0, 3),
            positions=random.randrange(3, 20),
            fastest=None if racer_id % 7 == 0 else float(random.randrange(40, 44)),
        )
        for racer_id in range(60)
    ]
    if case == "duplicates":
        records = [_standing(racer_id) for racer_id in range(60)]
    oracle = _oracle(records)
    if case == "sorted":
        records = list(oracle)
    elif case == "reverse":
        records = list(reversed(oracle))

    for sorter in SORTERS:
        result = sorter(records, compare_championship_standings)
        assert result.items == oracle
        assert result.comparisons > 0


@pytest.mark.parametrize("records", ([], [_standing(1)]))
def test_all_manual_sorts_handle_empty_and_singleton(
    records: list[ChampionshipStanding],
) -> None:
    for sorter in SORTERS:
        result = sorter(records, compare_championship_standings)
        assert result.items == tuple(records)
        assert result.comparisons == 0


def test_merge_sort_is_stable_for_comparator_equal_records() -> None:
    records = ((1, "first"), (0, "zero"), (1, "second"), (1, "third"))
    result = merge_sort(records, lambda left, right: (left[0] > right[0]) - (left[0] < right[0]))
    assert result.items == ((0, "zero"), (1, "first"), (1, "second"), (1, "third"))


@pytest.mark.parametrize("k", (0, 1, 17, 40))
def test_heap_top_k_matches_complete_ranking(k: int) -> None:
    random = Random(932)
    records = [
        _standing(
            racer_id,
            points=random.randrange(100),
            wins=random.randrange(5),
            positions=random.randrange(3, 30),
            fastest=None if racer_id % 9 == 0 else random.uniform(30, 80),
        )
        for racer_id in range(40)
    ]
    complete = merge_sort(records, compare_championship_standings).items

    result = top_k(records, k, compare_championship_standings)

    assert result.items == complete[:k]
    assert result.comparisons >= 0


def test_three_race_championship_aggregation_and_champion() -> None:
    championship = Championship(expected_races=3)
    championship.record_race(
        (
            _performance(0, 40, fastest=20),
            _performance(1, 41, fastest=19),
            _performance(2, 42, fastest=18),
            _performance(3, None),
        )
    )
    championship.record_race(
        (
            _performance(1, 40, fastest=18),
            _performance(0, 41, fastest=19),
            _performance(3, 42, fastest=17),
            _performance(2, 43, fastest=18),
        )
    )
    championship.record_race(
        (
            _performance(0, 40, fastest=18),
            _performance(1, 41, fastest=17),
            _performance(2, 42, fastest=16),
            _performance(3, 43, fastest=15),
        )
    )

    merge = championship.standings("merge").items
    assert merge == championship.standings("quick").items
    assert merge == championship.standings("heap").items
    assert merge == championship.top(4).items
    assert tuple(record.points for record in merge) == (68, 61, 42, 27)
    assert championship.complete is True
    assert championship.champion() == merge[0]
    assert championship.champion().racer_id == 0


def test_three_headless_races_feed_authoritative_championship_standings() -> None:
    championship = Championship(expected_races=3)
    for circuit in load_predefined_circuits():
        snapshot = RaceEngine(
            circuit,
            RaceConfig(laps=2, fixed_dt=0.1, time_limit=180),
        ).run_until_complete()
        assert all(racer.fastest_lap is not None for racer in snapshot.racers)
        championship.record_snapshot(snapshot)

    standings = championship.standings().items
    assert championship.complete is True
    assert len(standings) == 4
    assert all(record.races_entered == 3 for record in standings)
    assert all(record.best_fastest_lap is not None for record in standings)
    assert championship.champion() == standings[0]
    assert championship.top(2).items == standings[:2]


def test_champion_is_not_declared_before_final_race() -> None:
    championship = Championship(expected_races=3)
    championship.record_race((_performance(0, 10),))
    with pytest.raises(ValueError, match="final race"):
        championship.champion()


def test_incomplete_snapshot_is_rejected_without_recording_a_race() -> None:
    engine = RaceEngine(load_predefined_circuits()[0])
    championship = Championship()

    with pytest.raises(ValueError, match="incomplete"):
        championship.record_snapshot(engine.snapshot())

    assert championship.races_completed == 0
    assert championship.standings().items == ()


def test_between_lap_transfer_does_not_repeat_completed_checkpoint_credit() -> None:
    snapshot = RaceEngine(
        load_predefined_circuits()[0],
        RaceConfig(laps=2, fixed_dt=0.1, time_limit=34.3),
    ).run_until_complete()

    performances = performances_from_snapshot(snapshot)
    scored = score_race(performances)

    assert all(performance.laps_completed == 1 for performance in performances)
    assert all(performance.checkpoints_completed == 0 for performance in performances)
    assert tuple(award.performance.racer_id for award in scored.awards) == (0, 1, 2, 3)


def test_invalid_result_timing_is_rejected() -> None:
    with pytest.raises(ValueError, match="elapsed_time must equal finish_time"):
        RacePerformance(0, "R", True, 2, 10, 10, finish_time=5)
    with pytest.raises(ValueError, match="fastest_lap cannot exceed"):
        RacePerformance(
            0,
            "R",
            True,
            2,
            10,
            5,
            finish_time=5,
            fastest_lap=9,
        )
