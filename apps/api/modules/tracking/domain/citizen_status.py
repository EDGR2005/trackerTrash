"""Estado que ve el ciudadano para SU zona. La interfaz lo traduce a texto en español."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum

from modules.trips.domain.trip_state import TripStatus


class CitizenStatus(str, Enum):
    NOT_STARTED = "not_started"  # el recorrido de hoy aún no comienza
    ON_THE_WAY = "on_the_way"  # en camino, todavía lejos
    APPROACHING = "approaching"  # próximo
    IN_ZONE = "in_zone"  # atendiendo la zona
    PASSED = "passed"  # ya pasó
    PAUSED = "paused"  # recorrido pausado
    NO_SIGNAL = "no_signal"  # la unidad dejó de reportar


@dataclass(frozen=True)
class CitizenStatusInput:
    trip_status: TripStatus
    #: Última zona alcanzada por la unidad (orden en la ruta), o None si aún no llega a ninguna.
    current_zone_order: int | None
    #: Orden de la zona del ciudadano dentro de la ruta.
    citizen_zone_order: int
    last_signal_at: datetime | None
    now: datetime
    #: Segundos sin señal a partir de los cuales no se muestra la posición como vigente.
    stale_after_seconds: float
    #: Cuántas zonas antes se considera "próximo".
    approaching_within_zones: int


def derive_citizen_status(i: CitizenStatusInput) -> CitizenStatus:
    """
    Función pura: mismas entradas, mismo resultado. Fácil de probar.
    El orden de las comprobaciones importa:
      1. "ya pasó" es verdad aunque la unidad ya no transmita.
      2. La falta de señal solo importa mientras el camión aún no llega a la zona.
    """
    if i.trip_status in (TripStatus.CANCELLED, TripStatus.SCHEDULED):
        return CitizenStatus.NOT_STARTED
    if i.trip_status is TripStatus.FINISHED:
        return CitizenStatus.PASSED

    current = i.current_zone_order
    if current is not None and current > i.citizen_zone_order:
        return CitizenStatus.PASSED

    if i.trip_status is TripStatus.PAUSED:
        return CitizenStatus.PAUSED

    if i.last_signal_at is None:
        seconds_since_signal = float("inf")
    else:
        seconds_since_signal = (i.now - i.last_signal_at).total_seconds()
    if seconds_since_signal > i.stale_after_seconds:
        return CitizenStatus.NO_SIGNAL

    if current == i.citizen_zone_order:
        return CitizenStatus.IN_ZONE

    zones_away = i.citizen_zone_order - (-1 if current is None else current)
    if zones_away <= i.approaching_within_zones:
        return CitizenStatus.APPROACHING
    return CitizenStatus.ON_THE_WAY
