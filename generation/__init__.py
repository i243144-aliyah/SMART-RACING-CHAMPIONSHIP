"""Track construction and validation."""

from generation.backtracking import (
    BacktrackingResult,
    PlacementAssignment,
    PlacementRequest,
    SpacingRule,
    place_roles,
    place_roles_with_retries,
)
from generation.builder import (
    CircuitBuildError,
    build_all_predefined_circuits,
    build_predefined_circuit,
)
from generation.validator import CircuitValidationReport, validate_circuit

__all__ = [
    "BacktrackingResult",
    "CircuitBuildError",
    "CircuitValidationReport",
    "PlacementAssignment",
    "PlacementRequest",
    "SpacingRule",
    "place_roles",
    "place_roles_with_retries",
    "build_all_predefined_circuits",
    "build_predefined_circuit",
    "validate_circuit",
]

