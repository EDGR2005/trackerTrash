"""Consultas de lectura de Recorridos."""
from __future__ import annotations

from datetime import date

from .domain.trip_state import TripStatus
from .models import Incident, Trip

OPEN_STATUSES = (TripStatus.ACTIVE.value, TripStatus.PAUSED.value)


def get_trip(trip_id: int) -> Trip | None:
    return Trip.objects.select_related("route", "unit", "operator").filter(pk=trip_id).first()


def trips_on(on: date) -> list[Trip]:
    return list(Trip.objects.select_related("route", "unit", "operator").filter(date=on))


def trips_for_zone_on(zone_id: int, on: date) -> list[Trip]:
    """Recorridos de la fecha cuya ruta pasa por la zona."""
    return list(
        Trip.objects.select_related("route", "unit")
        .filter(date=on, route__route_zones__zone_id=zone_id)
        .distinct()
    )


def open_trips() -> list[Trip]:
    return list(Trip.objects.select_related("route", "unit").filter(status__in=OPEN_STATUSES))


def incidents_count_on(on: date) -> int:
    return Incident.objects.filter(trip__date=on).count()
