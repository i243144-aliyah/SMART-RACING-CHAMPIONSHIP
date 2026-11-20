"""Race scoring, shared total ranking, and three-race championship state."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from math import inf

from algorithms.sorting import SortResult, heap_sort, merge_sort, quick_sort
from algorithms.top_k import TopKResult, top_k
from models.championship import (
    ChampionshipStanding,
    RaceAward,
    RacePerformance,
    ScoredRace,
)
from models.race import RaceSnapshot


POSITION_POINTS = (25, 18, 15, 12, 10, 8, 6, 4, 2, 1)


def compare_race_performances(
    left: RacePerformance,
    right: RacePerformance,
) -> int:
    """Section 4.2 order; negative means ``left`` ranks ahead."""
    if left.finished != right.finished:
        return -1 if left.finished else 1
    if left.finished:
        assert left.finish_time is not None and right.finish_time is not None
        if left.finish_time != right.finish_time:
            return -1 if left.finish_time < right.finish_time else 1
    else:
        if left.laps_completed != right.laps_completed:
            return -1 if left.laps_completed > right.laps_completed else 1
        if left.checkpoints_completed != right.checkpoints_completed:
            return -1 if left.checkpoints_completed > right.checkpoints_completed else 1
        if left.elapsed_time != right.elapsed_time:
            return -1 if left.elapsed_time < right.elapsed_time else 1
    if left.racer_id == right.racer_id:
        return 0
    return -1 if left.racer_id < right.racer_id else 1


def compare_championship_standings(
    left: ChampionshipStanding,
    right: ChampionshipStanding,
) -> int:
    """The single total comparator required by Sections 4.6 and 5.5."""
    descending = (
        (left.points, right.points),
        (left.wins, right.wins),
    )
    for left_value, right_value in descending:
        if left_value != right_value:
            return -1 if left_value > right_value else 1
    if left.sum_finish_positions != right.sum_finish_positions:
        return -1 if left.sum_finish_positions < right.sum_finish_positions else 1
    left_lap = inf if left.best_fastest_lap is None else left.best_fastest_lap
    right_lap = inf if right.best_fastest_lap is None else right.best_fastest_lap
    if left_lap != right_lap:
        return -1 if left_lap < right_lap else 1
    if left.racer_id == right.racer_id:
        return 0
    return -1 if left.racer_id < right.racer_id else 1


def score_race(performances: Sequence[RacePerformance]) -> ScoredRace:
    """Order a race and apply points plus the documented unfinished policy."""
    seen: set[int] = set()
    for performance in performances:
        if performance.racer_id in seen:
            raise ValueError(f"duplicate racer id {performance.racer_id}")
        seen.add(performance.racer_id)
    ordered = merge_sort(performances, compare_race_performances).items
    field_size = len(ordered)
    awards: list[RaceAward] = []
    for index, performance in enumerate(ordered):
        position = index + 1
        points = (
            POSITION_POINTS[index]
            if performance.finished and index < len(POSITION_POINTS)
            else 0
        )
        contribution = position if performance.finished else field_size + 1
        awards.append(RaceAward(performance, position, points, contribution))
    return ScoredRace(tuple(awards))


def performances_from_snapshot(
    snapshot: RaceSnapshot,
    fastest_laps: Mapping[int, float] | None = None,
) -> tuple[RacePerformance, ...]:
    """Adapt the authoritative headless result without duplicating race rules."""
    lap_times = fastest_laps or {}
    known_ids = {racer.id for racer in snapshot.racers}
    unknown = tuple(racer_id for racer_id in lap_times if racer_id not in known_ids)
    if unknown:
        raise ValueError(f"fastest laps supplied for unknown racer ids {unknown}")
    return tuple(
        RacePerformance(
            racer_id=racer.id,
            racer_name=racer.name,
            finished=racer.finished,
            laps_completed=racer.lap,
            # Laps are compared first. During the Finish-to-Start transfer the
            # completed lap's checkpoints must not be credited a second time.
            checkpoints_completed=(
                0 if racer.returning_to_start else racer.next_checkpoint_index
            ),
            elapsed_time=racer.elapsed_time,
            finish_time=racer.finish_time,
            fastest_lap=lap_times.get(racer.id, racer.fastest_lap),
        )
        for racer in snapshot.racers
    )


@dataclass(slots=True)
class _Aggregate:
    racer_name: str
    points: int = 0
    wins: int = 0
    sum_finish_positions: int = 0
    best_fastest_lap: float | None = None
    races_entered: int = 0


class Championship:
    """Aggregate a fixed championship and expose all assessed ranking methods."""

    def __init__(self, *, expected_races: int = 3) -> None:
        if (
            isinstance(expected_races, bool)
            or not isinstance(expected_races, int)
            or expected_races <= 0
        ):
            raise ValueError("expected_races must be a positive integer")
        self.expected_races = expected_races
        self._aggregates: dict[int, _Aggregate] = {}
        self._roster: frozenset[int] | None = None
        self._races: list[ScoredRace] = []

    @property
    def races_completed(self) -> int:
        return len(self._races)

    @property
    def complete(self) -> bool:
        return self.races_completed == self.expected_races

    @property
    def race_history(self) -> tuple[ScoredRace, ...]:
        return tuple(self._races)

    def record_race(self, performances: Sequence[RacePerformance]) -> ScoredRace:
        if self.complete:
            raise ValueError("championship already has all expected races")
        scored = score_race(performances)
        roster = frozenset(award.performance.racer_id for award in scored.awards)
        if not roster:
            raise ValueError("a championship race requires at least one racer")
        if self._roster is None:
            self._roster = roster
        elif roster != self._roster:
            raise ValueError("every championship race must use the same racer roster")

        # Validate the complete batch before mutating any aggregate.
        for award in scored.awards:
            performance = award.performance
            aggregate = self._aggregates.get(performance.racer_id)
            if aggregate is not None and aggregate.racer_name != performance.racer_name:
                raise ValueError("racer names must remain stable across races")

        for award in scored.awards:
            performance = award.performance
            aggregate = self._aggregates.get(performance.racer_id)
            if aggregate is None:
                aggregate = _Aggregate(performance.racer_name)
                self._aggregates[performance.racer_id] = aggregate
            aggregate.points += award.points
            aggregate.wins += int(performance.finished and award.ordered_position == 1)
            aggregate.sum_finish_positions += award.finish_position_contribution
            aggregate.races_entered += 1
            if performance.fastest_lap is not None and (
                aggregate.best_fastest_lap is None
                or performance.fastest_lap < aggregate.best_fastest_lap
            ):
                aggregate.best_fastest_lap = performance.fastest_lap
        self._races.append(scored)
        return scored

    def record_snapshot(
        self,
        snapshot: RaceSnapshot,
        fastest_laps: Mapping[int, float] | None = None,
    ) -> ScoredRace:
        if not snapshot.complete:
            raise ValueError("cannot record an incomplete race snapshot")
        return self.record_race(performances_from_snapshot(snapshot, fastest_laps))

    def _records(self) -> tuple[ChampionshipStanding, ...]:
        return tuple(
            ChampionshipStanding(
                racer_id=racer_id,
                racer_name=aggregate.racer_name,
                points=aggregate.points,
                wins=aggregate.wins,
                sum_finish_positions=aggregate.sum_finish_positions,
                best_fastest_lap=aggregate.best_fastest_lap,
                races_entered=aggregate.races_entered,
            )
            for racer_id, aggregate in self._aggregates.items()
        )

    def standings(self, method: str = "merge") -> SortResult[ChampionshipStanding]:
        methods = {
            "merge": merge_sort,
            "quick": quick_sort,
            "heap": heap_sort,
        }
        try:
            algorithm = methods[method]
        except KeyError as exc:
            raise ValueError("method must be 'merge', 'quick', or 'heap'") from exc
        return algorithm(self._records(), compare_championship_standings)

    def top(self, k: int) -> TopKResult[ChampionshipStanding]:
        return top_k(self._records(), k, compare_championship_standings)

    def champion(self) -> ChampionshipStanding:
        if not self.complete:
            raise ValueError("champion is available only after the final race")
        return self.standings().items[0]
