"""Casos de uso de Recorridos: cambian el estado del recorrido y publican eventos."""
from __future__ import annotations

from datetime import datetime

from django.db import transaction
from django.utils import timezone

from modules.fleet import public as fleet
from shared.errors import AppError
from shared.events import TripFinished, TripStarted, bus

from .domain.trip_state import TripStatus, assert_transition
from .models import Incident, Trip


def _lock_owned_trip(trip_id: int, operator) -> Trip:
    """Bloquea la fila del recorrido y comprueba que pertenece al operador."""
    trip = Trip.objects.select_for_update().filter(pk=trip_id).first()
    if trip is None:
        raise AppError("El recorrido no existe", "not_found")
    if trip.operator_id != operator.id:
        raise AppError("Este recorrido no es tuyo", "forbidden")
    return trip


def start_today_trip(operator, now: datetime | None = None) -> Trip:
    """Inicia el recorrido de hoy según la asignación del operador. Es idempotente."""
    now = now or timezone.now()
    today = timezone.localdate(now)
    assignment = fleet.assignment_for_operator(operator.id, today)
    if assignment is None:
        raise AppError("No tienes una ruta asignada para hoy", "not_found")

    with transaction.atomic():
        trip, _ = Trip.objects.select_for_update().get_or_create(
            unit=assignment.unit, date=today,
            defaults={"route": assignment.route, "operator": operator, "status": TripStatus.SCHEDULED.value},
        )
        if trip.operator_id != operator.id:
            raise AppError("El recorrido de hoy de esta unidad es de otro operador", "forbidden")
        if trip.status == TripStatus.ACTIVE.value:
            return trip
        assert_transition(TripStatus(trip.status), TripStatus.ACTIVE)
        trip.status = TripStatus.ACTIVE.value
        trip.started_at = now
        trip.save(update_fields=["status", "started_at"])
        event = TripStarted(trip_id=str(trip.id), route_id=str(trip.route_id))
        transaction.on_commit(lambda: bus.emit(event))
    return trip


def pause_trip(trip_id: int, operator) -> Trip:
    with transaction.atomic():
        trip = _lock_owned_trip(trip_id, operator)
        assert_transition(TripStatus(trip.status), TripStatus.PAUSED)
        trip.status = TripStatus.PAUSED.value
        trip.save(update_fields=["status"])
    return trip


def resume_trip(trip_id: int, operator) -> Trip:
    with transaction.atomic():
        trip = _lock_owned_trip(trip_id, operator)
        assert_transition(TripStatus(trip.status), TripStatus.ACTIVE)
        trip.status = TripStatus.ACTIVE.value
        trip.save(update_fields=["status"])
    return trip


def finish_trip(trip_id: int, operator, now: datetime | None = None) -> Trip:
    now = now or timezone.now()
    with transaction.atomic():
        trip = _lock_owned_trip(trip_id, operator)
        assert_transition(TripStatus(trip.status), TripStatus.FINISHED)
        trip.status = TripStatus.FINISHED.value
        trip.finished_at = now
        trip.save(update_fields=["status", "finished_at"])
        event = TripFinished(trip_id=str(trip.id), route_id=str(trip.route_id))
        transaction.on_commit(lambda: bus.emit(event))
    return trip


def report_incident(trip_id: int, operator, kind: str, note: str = "") -> Incident:
    with transaction.atomic():
        trip = _lock_owned_trip(trip_id, operator)
        if trip.status not in (TripStatus.ACTIVE.value, TripStatus.PAUSED.value):
            raise AppError("Solo se pueden reportar incidencias de un recorrido abierto", "conflict")
        return Incident.objects.create(trip=trip, kind=kind, note=note.strip())
