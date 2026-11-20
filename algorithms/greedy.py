"""Deterministic benefit-to-cost 0/1 selection heuristic."""

from __future__ import annotations

from algorithms.selection import (
    SelectionItem,
    SelectionResult,
    ordered_unique_items,
    validate_capacity,
)
from algorithms.common import TraceSink, TraceStep


def _comes_before(left: SelectionItem, right: SelectionItem) -> bool:
    if left.cost == 0 or right.cost == 0:
        if left.cost == 0 and right.cost != 0:
            return left.benefit > 0
        if right.cost == 0 and left.cost != 0:
            return not (right.benefit > 0)
        return left.id < right.id
    left_cross = left.benefit * right.cost
    right_cross = right.benefit * left.cost
    if left_cross != right_cross:
        return left_cross > right_cross
    return left.id < right.id


def _ratio_order(items: tuple[SelectionItem, ...]) -> tuple[SelectionItem, ...]:
    ordered: list[SelectionItem] = []
    for item in items:
        index = 0
        while index < len(ordered) and not _comes_before(item, ordered[index]):
            index += 1
        ordered.insert(index, item)
    return tuple(ordered)


def greedy_select(
    items: tuple[SelectionItem, ...],
    capacity: int,
    *,
    trace: TraceSink | None = None,
) -> SelectionResult:
    """Select feasible items by decreasing benefit/cost ratio.

    Zero-cost positive-benefit items are processed first by lower ID. Zero-cost
    zero-benefit items are deliberately ignored. Positive-cost equal ratios use
    lower item ID. This is a feasible heuristic, not an optimality guarantee.
    Time is ``O(m²)`` for the explicit insertion ordering and space is ``O(m)``.
    """
    validate_capacity(capacity)
    validated = ordered_unique_items(items)
    # Zero-benefit items cannot improve the heuristic and are ignored, including
    # the explicitly required zero-cost/zero-benefit case.
    candidates = tuple(item for item in validated if item.benefit > 0)
    ordered = _ratio_order(candidates)
    selected: list[SelectionItem] = []
    used = 0
    examined = 0
    for item in ordered:
        examined += 1
        if used + item.cost <= capacity:
            selected.append(item)
            used += item.cost
            action = "select"
        else:
            action = "skip"
        if trace is not None:
            trace.record(
                TraceStep(
                    "greedy_ratio",
                    action,
                    vertex_id=item.id,
                    frontier=tuple(chosen.id for chosen in selected),
                    value=float(used),
                )
            )
    return SelectionResult(
        algorithm="greedy_ratio",
        capacity=capacity,
        selected_items=tuple(selected),
        total_cost=used,
        total_benefit=sum(item.benefit for item in selected),
        state_count=examined,
    )

