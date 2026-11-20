"""0/1 Knapsack dynamic programming with reconstruction."""

from __future__ import annotations

from algorithms.selection import (
    SelectionItem,
    SelectionResult,
    ordered_unique_items,
    validate_capacity,
)
from algorithms.common import TraceSink, TraceStep


def knapsack_01(
    items: tuple[SelectionItem, ...],
    capacity: int,
    *,
    trace: TraceSink | None = None,
) -> SelectionResult:
    """Solve 0/1 Knapsack exactly using the Section 5.3 recurrence.

    State ``dp[i][b]`` is the maximum benefit using the first ``i`` items with
    integer scalar budget ``b``. Base states are ``dp[0][b] = 0``. For item
    ``i`` with cost ``c`` and benefit ``v``:

    ``dp[i][b] = dp[i-1][b]`` when ``c > b``; otherwise it is
    ``max(dp[i-1][b], dp[i-1][b-c] + v)``.

    Equal-benefit ties exclude the later (higher-ID) item, making reconstruction
    deterministic. Zero-cost positive items are included once through the
    previous-row transition. Time and space are ``O(mB)``; ``state_count`` is
    exactly ``(m+1)(B+1)``, including the initialized base row.
    """
    validate_capacity(capacity)
    ordered = ordered_unique_items(items)
    item_count = len(ordered)
    table = [[0] * (capacity + 1) for _ in range(item_count + 1)]
    take = [[False] * (capacity + 1) for _ in range(item_count + 1)]

    for item_index in range(1, item_count + 1):
        item = ordered[item_index - 1]
        previous = table[item_index - 1]
        current = table[item_index]
        for budget in range(capacity + 1):
            excluded = previous[budget]
            current[budget] = excluded
            if item.cost <= budget:
                included = previous[budget - item.cost] + item.benefit
                if included > excluded:
                    current[budget] = included
                    take[item_index][budget] = True
            if trace is not None:
                trace.record(
                    TraceStep(
                        "knapsack_dp",
                        "take" if take[item_index][budget] else "exclude",
                        vertex_id=item.id,
                        neighbor_id=budget,
                        value=float(current[budget]),
                    )
                )

    selected_reversed: list[SelectionItem] = []
    remaining = capacity
    for item_index in range(item_count, 0, -1):
        if take[item_index][remaining]:
            item = ordered[item_index - 1]
            selected_reversed.append(item)
            remaining -= item.cost
    selected_reversed.reverse()
    selected = tuple(selected_reversed)
    if trace is not None:
        trace.record(
            TraceStep(
                "knapsack_dp",
                "reconstruct",
                frontier=tuple(item.id for item in selected),
                value=float(table[item_count][capacity]),
            )
        )
    return SelectionResult(
        algorithm="dynamic_programming",
        capacity=capacity,
        selected_items=selected,
        total_cost=sum(item.cost for item in selected),
        total_benefit=table[item_count][capacity],
        state_count=(item_count + 1) * (capacity + 1),
    )

