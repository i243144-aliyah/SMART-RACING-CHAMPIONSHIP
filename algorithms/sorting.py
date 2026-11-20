"""Manual comparator-based sorting algorithms for championship rankings."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Generic, TypeVar

from algorithms.common import TraceSink, TraceStep


ItemT = TypeVar("ItemT")
Comparator = Callable[[ItemT, ItemT], int]


@dataclass(frozen=True, slots=True)
class SortResult(Generic[ItemT]):
    items: tuple[ItemT, ...]
    comparisons: int


class _Counter(Generic[ItemT]):
    def __init__(self, compare: Comparator[ItemT]) -> None:
        self.compare_function = compare
        self.count = 0

    def compare(self, left: ItemT, right: ItemT) -> int:
        self.count += 1
        return self.compare_function(left, right)


def _trace_order(items: list[ItemT]) -> tuple[int, ...]:
    return tuple(
        int(getattr(item, "racer_id", index))
        for index, item in enumerate(items)
    )


def merge_sort(
    values: Sequence[ItemT],
    compare: Comparator[ItemT],
    *,
    trace: TraceSink | None = None,
) -> SortResult[ItemT]:
    """Stable ``O(n log n)`` sort using ``O(n)`` merge storage."""
    counter = _Counter(compare)

    def divide(items: list[ItemT]) -> list[ItemT]:
        if len(items) < 2:
            return items
        middle = len(items) // 2
        left = divide(items[:middle])
        right = divide(items[middle:])
        merged: list[ItemT] = []
        left_index = 0
        right_index = 0
        while left_index < len(left) and right_index < len(right):
            if counter.compare(left[left_index], right[right_index]) <= 0:
                merged.append(left[left_index])
                left_index += 1
            else:
                merged.append(right[right_index])
                right_index += 1
        while left_index < len(left):
            merged.append(left[left_index])
            left_index += 1
        while right_index < len(right):
            merged.append(right[right_index])
            right_index += 1
        if trace is not None:
            trace.record(
                TraceStep(
                    "merge_sort",
                    "merge",
                    frontier=_trace_order(merged),
                    value=float(counter.count),
                )
            )
        return merged

    result = divide(list(values))
    return SortResult(tuple(result), counter.count)


def quick_sort(
    values: Sequence[ItemT],
    compare: Comparator[ItemT],
    *,
    trace: TraceSink | None = None,
) -> SortResult[ItemT]:
    """Median-of-three, in-place three-way Quick Sort.

    Average time is ``O(n log n)`` and worst-case time/recursion depth is
    ``O(n^2)``/``O(n)``. Three-way partitioning avoids repeated recursion over
    comparator-equal records.
    """
    items = list(values)
    counter = _Counter(compare)

    def median_index(low: int, high: int) -> int:
        middle = low + (high - low) // 2
        a, b, c = low, middle, high
        if counter.compare(items[a], items[b]) > 0:
            a, b = b, a
        if counter.compare(items[b], items[c]) > 0:
            b, c = c, b
        if counter.compare(items[a], items[b]) > 0:
            a, b = b, a
        return b

    def partition(low: int, high: int) -> tuple[int, int]:
        pivot = items[median_index(low, high)]
        lower = low
        index = low
        upper = high
        while index <= upper:
            relation = counter.compare(items[index], pivot)
            if relation < 0:
                items[lower], items[index] = items[index], items[lower]
                lower += 1
                index += 1
            elif relation > 0:
                items[index], items[upper] = items[upper], items[index]
                upper -= 1
            else:
                index += 1
        if trace is not None:
            trace.record(
                TraceStep(
                    "quick_sort",
                    f"partition[{low}:{high}]",
                    frontier=_trace_order(items),
                    value=float(counter.count),
                )
            )
        return lower, upper

    def sort_range(low: int, high: int) -> None:
        if low >= high:
            return
        equal_start, equal_end = partition(low, high)
        sort_range(low, equal_start - 1)
        sort_range(equal_end + 1, high)

    sort_range(0, len(items) - 1)
    return SortResult(tuple(items), counter.count)


def heap_sort(
    values: Sequence[ItemT],
    compare: Comparator[ItemT],
    *,
    trace: TraceSink | None = None,
) -> SortResult[ItemT]:
    """In-place ``O(n log n)`` Heap Sort with ``O(1)`` auxiliary heap state."""
    items = list(values)
    counter = _Counter(compare)

    def sift_down(root: int, size: int) -> None:
        while True:
            left = 2 * root + 1
            if left >= size:
                return
            worse = left
            right = left + 1
            if right < size and counter.compare(items[right], items[left]) > 0:
                worse = right
            if counter.compare(items[worse], items[root]) <= 0:
                return
            items[root], items[worse] = items[worse], items[root]
            if trace is not None:
                trace.record(
                    TraceStep(
                        "heap_sort",
                        "sift_swap",
                        vertex_id=root,
                        neighbor_id=worse,
                        frontier=_trace_order(items),
                        value=float(counter.count),
                    )
                )
            root = worse

    for root in range(len(items) // 2 - 1, -1, -1):
        sift_down(root, len(items))
    for end in range(len(items) - 1, 0, -1):
        items[0], items[end] = items[end], items[0]
        if trace is not None:
            trace.record(
                TraceStep(
                    "heap_sort",
                    "extract_max",
                    vertex_id=end,
                    frontier=_trace_order(items),
                    value=float(counter.count),
                )
            )
        sift_down(0, end)
    return SortResult(tuple(items), counter.count)
