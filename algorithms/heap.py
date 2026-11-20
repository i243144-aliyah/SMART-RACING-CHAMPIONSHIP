"""Manual deterministic binary min-heap used by assessed algorithms."""

from __future__ import annotations

from dataclasses import dataclass
from collections.abc import Callable
from typing import Generic, TypeVar


ItemT = TypeVar("ItemT")
HeapKey = tuple[float | int, ...]


@dataclass(frozen=True, slots=True)
class _Entry(Generic[ItemT]):
    key: HeapKey
    sequence: int
    item: ItemT


class BinaryMinHeap(Generic[ItemT]):
    """Binary heap with stable sequence tie-breaking; no ``heapq`` dependency."""

    def __init__(self) -> None:
        self._entries: list[_Entry[ItemT]] = []
        self._next_sequence = 0

    def __len__(self) -> int:
        return len(self._entries)

    def __bool__(self) -> bool:
        return bool(self._entries)

    @staticmethod
    def _less(left: _Entry[ItemT], right: _Entry[ItemT]) -> bool:
        return (left.key, left.sequence) < (right.key, right.sequence)

    def push(self, key: HeapKey, item: ItemT) -> None:
        entry = _Entry(key, self._next_sequence, item)
        self._next_sequence += 1
        self._entries.append(entry)
        index = len(self._entries) - 1
        while index > 0:
            parent = (index - 1) // 2
            if not self._less(self._entries[index], self._entries[parent]):
                break
            self._entries[index], self._entries[parent] = (
                self._entries[parent],
                self._entries[index],
            )
            index = parent

    def peek(self) -> tuple[HeapKey, ItemT]:
        if not self._entries:
            raise IndexError("peek from empty heap")
        entry = self._entries[0]
        return entry.key, entry.item

    def pop(self) -> tuple[HeapKey, ItemT]:
        if not self._entries:
            raise IndexError("pop from empty heap")
        root = self._entries[0]
        last = self._entries.pop()
        if self._entries:
            self._entries[0] = last
            index = 0
            while True:
                left = 2 * index + 1
                right = left + 1
                smallest = index
                if left < len(self._entries) and self._less(
                    self._entries[left], self._entries[smallest]
                ):
                    smallest = left
                if right < len(self._entries) and self._less(
                    self._entries[right], self._entries[smallest]
                ):
                    smallest = right
                if smallest == index:
                    break
                self._entries[index], self._entries[smallest] = (
                    self._entries[smallest],
                    self._entries[index],
                )
                index = smallest
        return root.key, root.item


class BinaryComparatorHeap(Generic[ItemT]):
    """Binary heap driven by the same comparator as its consuming algorithm.

    ``compare(left, right) < 0`` means ``left`` has higher heap priority.
    Sequence numbers make otherwise equal items deterministic without changing
    the supplied domain comparator.
    """

    def __init__(self, compare: Callable[[ItemT, ItemT], int]) -> None:
        self._items: list[tuple[ItemT, int]] = []
        self._compare = compare
        self._next_sequence = 0
        self.comparisons = 0

    def __len__(self) -> int:
        return len(self._items)

    def __bool__(self) -> bool:
        return bool(self._items)

    def _higher_priority(
        self,
        left: tuple[ItemT, int],
        right: tuple[ItemT, int],
    ) -> bool:
        self.comparisons += 1
        result = self._compare(left[0], right[0])
        return result < 0 or (result == 0 and left[1] < right[1])

    def push(self, item: ItemT) -> None:
        entry = (item, self._next_sequence)
        self._next_sequence += 1
        self._items.append(entry)
        index = len(self._items) - 1
        while index > 0:
            parent = (index - 1) // 2
            if not self._higher_priority(self._items[index], self._items[parent]):
                break
            self._items[index], self._items[parent] = (
                self._items[parent],
                self._items[index],
            )
            index = parent

    def peek(self) -> ItemT:
        if not self._items:
            raise IndexError("peek from empty heap")
        return self._items[0][0]

    def pop(self) -> ItemT:
        if not self._items:
            raise IndexError("pop from empty heap")
        root = self._items[0][0]
        last = self._items.pop()
        if self._items:
            self._items[0] = last
            index = 0
            while True:
                left = 2 * index + 1
                right = left + 1
                highest = index
                if left < len(self._items) and self._higher_priority(
                    self._items[left], self._items[highest]
                ):
                    highest = left
                if right < len(self._items) and self._higher_priority(
                    self._items[right], self._items[highest]
                ):
                    highest = right
                if highest == index:
                    break
                self._items[index], self._items[highest] = (
                    self._items[highest],
                    self._items[index],
                )
                index = highest
        return root

