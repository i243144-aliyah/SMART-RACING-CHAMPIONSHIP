"""Shared validated records for pickup selection algorithms."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class SelectionItem:
    """One indivisible item with integer scalar planning cost and benefit."""

    id: int
    cost: int
    benefit: int
    label: str = ""

    def __post_init__(self) -> None:
        for field_name, value in (
            ("id", self.id),
            ("cost", self.cost),
            ("benefit", self.benefit),
        ):
            if isinstance(value, bool) or not isinstance(value, int):
                raise ValueError(f"{field_name} must be an integer")
        if self.id < 0:
            raise ValueError("id must be non-negative")
        if self.cost < 0:
            raise ValueError("cost must be non-negative")
        if self.benefit < 0:
            raise ValueError("benefit must be non-negative")


@dataclass(frozen=True, slots=True)
class SelectionResult:
    algorithm: str
    capacity: int
    selected_items: tuple[SelectionItem, ...]
    total_cost: int
    total_benefit: int
    state_count: int


def validate_capacity(capacity: int) -> None:
    if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity < 0:
        raise ValueError("capacity must be a non-negative integer")


def ordered_unique_items(items: tuple[SelectionItem, ...]) -> tuple[SelectionItem, ...]:
    """Return items by lower ID using explicit insertion, rejecting duplicate IDs."""
    ordered: list[SelectionItem] = []
    seen: set[int] = set()
    for item in items:
        if not isinstance(item, SelectionItem):
            raise ValueError("all items must be SelectionItem records")
        if item.id in seen:
            raise ValueError(f"duplicate item id {item.id}")
        seen.add(item.id)
        index = 0
        while index < len(ordered) and ordered[index].id < item.id:
            index += 1
        ordered.insert(index, item)
    return tuple(ordered)

