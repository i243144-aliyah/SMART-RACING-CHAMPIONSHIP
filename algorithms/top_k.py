"""Size-k custom-heap selection using a caller's total comparator."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Generic, TypeVar, cast

from algorithms.heap import BinaryComparatorHeap


ItemT = TypeVar("ItemT")


@dataclass(frozen=True, slots=True)
class TopKResult(Generic[ItemT]):
    items: tuple[ItemT, ...]
    comparisons: int


def top_k(
    values: Sequence[ItemT],
    k: int,
    compare: Callable[[ItemT, ItemT], int],
) -> TopKResult[ItemT]:
    """Return the best ``k`` records in total order in ``O(n log k)`` time."""
    if isinstance(k, bool) or not isinstance(k, int) or k < 0 or k > len(values):
        raise ValueError("k must be an integer between zero and the input size")
    if k == 0:
        return TopKResult((), 0)

    # Reversing the total comparator makes the worst retained item the root.
    retained = BinaryComparatorHeap(lambda left, right: compare(right, left))
    for value in values:
        retained.push(value)
        if len(retained) > k:
            retained.pop()

    ordered: list[ItemT | None] = [None] * k
    for index in range(k - 1, -1, -1):
        ordered[index] = retained.pop()
    return TopKResult(cast(tuple[ItemT, ...], tuple(ordered)), retained.comparisons)
