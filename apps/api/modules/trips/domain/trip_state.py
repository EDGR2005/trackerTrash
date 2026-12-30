"""Estados de un recorrido (lado operación) y sus transiciones permitidas."""
from __future__ import annotations

from enum import Enum

from shared.errors import AppError


class TripStatus(str, Enum):
    SCHEDULED = "scheduled"
    ACTIVE = "active"
    PAUSED = "paused"
    FINISHED = "finished"
    CANCELLED = "cancelled"


_TRANSITIONS: dict[TripStatus, frozenset[TripStatus]] = {
    TripStatus.SCHEDULED: frozenset({TripStatus.ACTIVE, TripStatus.CANCELLED}),
    TripStatus.ACTIVE: frozenset({TripStatus.PAUSED, TripStatus.FINISHED}),
    TripStatus.PAUSED: frozenset({TripStatus.ACTIVE, TripStatus.FINISHED}),
    TripStatus.FINISHED: frozenset(),
    TripStatus.CANCELLED: frozenset(),
}


def can_transition(src: TripStatus, dst: TripStatus) -> bool:
    return dst in _TRANSITIONS[src]


def assert_transition(src: TripStatus, dst: TripStatus) -> None:
    if not can_transition(src, dst):
        raise AppError(f'Un recorrido "{src.value}" no puede pasar a "{dst.value}"', "conflict")
