"""Manual deterministic binary min-heap used by assessed algorithms."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Generic, TypeVar


ItemT = TypeVar("ItemT")


@dataclass(frozen=True, slots=True)
class _Entry(Generic[ItemT]):
    key: tuple[float, int]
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

    def push(self, key: tuple[float, int], item: ItemT) -> None:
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

    def peek(self) -> tuple[tuple[float, int], ItemT]:
        if not self._entries:
            raise IndexError("peek from empty heap")
        entry = self._entries[0]
        return entry.key, entry.item

    def pop(self) -> tuple[tuple[float, int], ItemT]:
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

