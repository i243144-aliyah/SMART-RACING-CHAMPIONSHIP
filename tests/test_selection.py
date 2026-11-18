"""Exact DP, deterministic greedy, and independent exhaustive-oracle tests."""

from __future__ import annotations

from itertools import product

import pytest

from algorithms.dp import knapsack_01
from algorithms.greedy import greedy_select
from algorithms.selection import SelectionItem


def exhaustive_benefit(items: tuple[SelectionItem, ...], capacity: int) -> int:
    """Independent subset oracle for deliberately small instances."""
    best = 0
    for choices in product((False, True), repeat=len(items)):
        cost = sum(item.cost for item, chosen in zip(items, choices) if chosen)
        benefit = sum(item.benefit for item, chosen in zip(items, choices) if chosen)
        if cost <= capacity:
            best = max(best, benefit)
    return best


@pytest.mark.parametrize(
    ("items", "capacity", "greedy_benefit", "optimal_benefit"),
    [
        # Supplied example: greedy takes A; DP takes B+C.
        (
            (
                SelectionItem(1, 6, 30, "A"),
                SelectionItem(2, 5, 24, "B"),
                SelectionItem(3, 5, 24, "C"),
            ),
            10,
            30,
            48,
        ),
        # Team case 1: A blocks B+C.
        (
            (
                SelectionItem(1, 4, 20, "A"),
                SelectionItem(2, 3, 14, "B"),
                SelectionItem(3, 3, 14, "C"),
            ),
            6,
            20,
            28,
        ),
        # Team case 2: another high-ratio item blocks a better pair.
        (
            (
                SelectionItem(1, 5, 30, "A"),
                SelectionItem(2, 4, 23, "B"),
                SelectionItem(3, 4, 23, "C"),
            ),
            8,
            30,
            46,
        ),
    ],
)
def test_required_greedy_suboptimal_cases(
    items: tuple[SelectionItem, ...],
    capacity: int,
    greedy_benefit: int,
    optimal_benefit: int,
) -> None:
    greedy = greedy_select(items, capacity)
    dp = knapsack_01(items, capacity)

    assert greedy.total_benefit == greedy_benefit
    assert dp.total_benefit == optimal_benefit
    assert greedy.total_benefit < dp.total_benefit
    assert dp.total_benefit == exhaustive_benefit(items, capacity)


@pytest.mark.parametrize(
    ("items", "capacity"),
    [
        ((), 0),
        ((SelectionItem(1, 1, 1),), 0),
        ((SelectionItem(1, 0, 7), SelectionItem(2, 2, 5)), 2),
        (
            (
                SelectionItem(8, 3, 4),
                SelectionItem(2, 2, 3),
                SelectionItem(5, 4, 8),
                SelectionItem(1, 1, 1),
            ),
            6,
        ),
        (
            tuple(SelectionItem(index, index % 4, (index * 3) % 7) for index in range(7)),
            9,
        ),
    ],
)
def test_dp_matches_exhaustive_oracle(
    items: tuple[SelectionItem, ...], capacity: int
) -> None:
    result = knapsack_01(items, capacity)
    assert result.total_benefit == exhaustive_benefit(items, capacity)
    assert result.total_cost <= capacity
    assert result.state_count == (len(items) + 1) * (capacity + 1)


def test_zero_cost_handling_and_reconstruction() -> None:
    items = (
        SelectionItem(3, 2, 4),
        SelectionItem(1, 0, 5),
        SelectionItem(2, 0, 0),
    )

    dp = knapsack_01(items, 2)
    greedy = greedy_select(items, 2)

    assert [item.id for item in dp.selected_items] == [1, 3]
    assert [item.id for item in greedy.selected_items] == [1, 3]
    assert dp.total_benefit == greedy.total_benefit == 9
    assert all(item.id != 2 for item in greedy.selected_items)


def test_greedy_equal_ratio_uses_lower_item_id() -> None:
    items = (SelectionItem(9, 2, 4), SelectionItem(2, 1, 2))
    result = greedy_select(items, 2)
    assert [item.id for item in result.selected_items] == [2]


def test_selection_validation_rejects_invalid_or_duplicate_items() -> None:
    with pytest.raises(ValueError, match="non-negative"):
        SelectionItem(1, -1, 2)
    duplicate = (SelectionItem(1, 1, 1), SelectionItem(1, 2, 3))
    with pytest.raises(ValueError, match="duplicate"):
        knapsack_01(duplicate, 3)

