"""Single checkpoint-credit policy shared by planning and future race state."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CheckpointProgress:
    next_index: int
    credited_checkpoint_ids: tuple[int, ...]


def advance_checkpoint_progress(
    visited_vertex_ids: tuple[int, ...],
    ordered_checkpoint_ids: tuple[int, ...],
    *,
    next_index: int = 0,
) -> CheckpointProgress:
    """Credit only the next required checkpoint as vertices are visited.

    Passing a later checkpoint is physically legal but gives no credit. It must
    be visited again after preceding checkpoints have been credited. The future
    race engine must call this same function on vertex-arrival sequences.
    """
    if not 0 <= next_index <= len(ordered_checkpoint_ids):
        raise ValueError("next_index is outside the checkpoint sequence")
    if len(set(ordered_checkpoint_ids)) != len(ordered_checkpoint_ids):
        raise ValueError("ordered checkpoint IDs must be unique")

    credited: list[int] = []
    current_index = next_index
    for vertex_id in visited_vertex_ids:
        if current_index >= len(ordered_checkpoint_ids):
            break
        if vertex_id == ordered_checkpoint_ids[current_index]:
            credited.append(vertex_id)
            current_index += 1
    return CheckpointProgress(current_index, tuple(credited))

