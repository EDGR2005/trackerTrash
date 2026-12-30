"""Recepción de posiciones."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Sequence

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from modules.fleet import public as fleet
from modules.trips.public import TripStatus, get_trip
from shared.errors import AppError
from shared.events import PositionReceived, TripZoneReached, bus

from .domain.position_validation import PositionLimits, RawPosition, is_acceptable_position
from .domain.zone_detection import ZoneRef, detect_zone_reached
from .models import LastPosition, Position, TripProgress


@dataclass(frozen=True)
class IngestResult:
    received: int
    accepted: int
    rejected: int


def ingest_positions(trip_id: int, operator, raw_positions: Sequence[dict[str, Any]],
                     now: datetime | None = None) -> IngestResult:
    """
    Valida y guarda un lote de posiciones, actualiza la última posición de la unidad y el avance
    por zonas, y publica los eventos. El teléfono puede mandar varias posiciones juntas si estuvo sin señal.
    """
    now = now or timezone.now()
    trip = get_trip(trip_id)
    if trip is None:
        raise AppError("El recorrido no existe", "not_found")
    if trip.operator_id != operator.id:
        raise AppError("Este recorrido no es tuyo", "forbidden")
    if trip.status != TripStatus.ACTIVE.value:
        raise AppError("El recorrido no está activo: no se aceptan posiciones", "conflict")

    limits = PositionLimits(
        now=now,
        max_age_seconds=settings.POSITION_MAX_AGE_SECONDS,
        max_future_seconds=settings.POSITION_MAX_FUTURE_SECONDS,
    )
    by_time: dict[datetime, dict[str, Any]] = {}
    for p in raw_positions:
        if is_acceptable_position(RawPosition(p["lat"], p["lng"], p["recorded_at"]), limits):
            by_time[p["recorded_at"]] = p  # dentro del lote, la misma hora cuenta una sola vez
    accepted = sorted(by_time.values(), key=lambda p: p["recorded_at"])
    result = IngestResult(received=len(raw_positions), accepted=len(accepted),
                          rejected=len(raw_positions) - len(accepted))
    if not accepted:
        return result

    zones = [
        ZoneRef(order=z["order"], lat=z["lat"], lng=z["lng"], radius_m=z["radius_m"])
        for z in fleet.route_zone_points(trip.route_id)
        if z["lat"] is not None
    ]
    reached: list[int] = []

    with transaction.atomic():
        Position.objects.bulk_create(
            [Position(trip_id=trip.id, lat=p["lat"], lng=p["lng"], accuracy_m=p.get("accuracy_m"),
                      recorded_at=p["recorded_at"]) for p in accepted],
            ignore_conflicts=True,
        )

        latest = accepted[-1]
        last = LastPosition.objects.select_for_update().filter(unit_id=trip.unit_id).first()
        if last is None:
            LastPosition.objects.create(unit_id=trip.unit_id, trip_id=trip.id, lat=latest["lat"], lng=latest["lng"],
                                        recorded_at=latest["recorded_at"], received_at=now)
        elif last.trip_id != trip.id or latest["recorded_at"] >= last.recorded_at:
            last.trip_id = trip.id
            last.lat, last.lng = latest["lat"], latest["lng"]
            last.recorded_at, last.received_at = latest["recorded_at"], now
            last.save()

        progress, _ = TripProgress.objects.select_for_update().get_or_create(trip_id=trip.id)
        current = progress.current_zone_order
        for p in accepted:  # en orden cronológico: un lote atrasado puede cruzar varias zonas
            order = detect_zone_reached(p["lat"], p["lng"], zones, current)
            if order is not None:
                current = order
                reached.append(order)
        if reached:
            progress.current_zone_order = current
            progress.save(update_fields=["current_zone_order", "updated_at"])

        zone_by_order = {z["order"]: z["zone_id"] for z in fleet.route_zone_points(trip.route_id)}
        events: list[object] = [
            PositionReceived(trip_id=str(trip.id), unit_id=str(trip.unit_id), lat=latest["lat"], lng=latest["lng"],
                             recorded_at=latest["recorded_at"])
        ] + [
            TripZoneReached(trip_id=str(trip.id), route_id=str(trip.route_id),
                            zone_id=str(zone_by_order[o]), zone_order=o)
            for o in reached
        ]

        def _publish() -> None:
            for event in events:
                bus.emit(event)

        transaction.on_commit(_publish)
    return result
