"""Consultas de lectura de Seguimiento: lo que ve el público y el tablero de administración."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from django.conf import settings
from django.utils import timezone

from modules.fleet import public as fleet
from modules.trips import public as trips

from .domain.citizen_status import CitizenStatus, CitizenStatusInput, derive_citizen_status
from .domain.eta import EtaInput, RouteProgressEta
from .models import LastPosition, TripProgress

Signal = str  # "live" | "stale"

# Si hay varios recorridos de la fecha que pasan por la zona, se prefiere el más relevante.
_PRIORITY = {"active": 0, "paused": 1, "finished": 2, "scheduled": 3, "cancelled": 4}


def _signal(last_at: datetime | None, now: datetime) -> Signal:
    if last_at is None or (now - last_at).total_seconds() > settings.STALE_AFTER_SECONDS:
        return "stale"
    return "live"


def _public_unit(trip, last: LastPosition | None, now: datetime) -> dict[str, Any]:
    return {
        "unit_id": trip.unit_id,
        "label": trip.unit.label,
        "route_name": trip.route.name,
        "lat": last.lat if last else None,
        "lng": last.lng if last else None,
        "last_signal_at": last.recorded_at if last else None,
        "signal": _signal(last.recorded_at if last else None, now),
    }


def _last_positions(unit_ids: list[int]) -> dict[int, LastPosition]:
    return {lp.unit_id: lp for lp in LastPosition.objects.filter(unit_id__in=unit_ids)}


def get_zone_status(zone, now: datetime | None = None) -> dict[str, Any]:
    """Estado del servicio para la zona de un ciudadano. Función de lectura: no modifica nada."""
    now = now or timezone.now()
    today = timezone.localdate(now)
    base = {
        "zone_id": zone.id, "zone_name": zone.name, "route_id": None, "route_name": None, "zone_lat": zone.lat, "zone_lng": zone.lng, "status": CitizenStatus.NOT_STARTED.value,
        "eta_minutes": None, "window_start": None, "window_end": None, "last_signal_at": None, "unit": None,
    }
    candidates = trips.trips_for_zone_on(zone.id, today)
    if not candidates:
        # Aún no hay recorrido hoy: se muestra al menos el horario de la ruta que pasa por la zona.
        route = fleet.first_route_for_zone(zone.id)
        if route:
            base["route_id"], base["route_name"] = route.id, route.name
        window = fleet.schedule_window(route.id, today.weekday()) if route else None
        if window:
            base["window_start"], base["window_end"] = window[0].strftime("%H:%M"), window[1].strftime("%H:%M")
        return base
    trip = min(candidates, key=lambda t: _PRIORITY[t.status])
    base["route_id"], base["route_name"] = trip.route_id, trip.route.name

    window = fleet.schedule_window(trip.route_id, today.weekday())
    if window:
        base["window_start"], base["window_end"] = window[0].strftime("%H:%M"), window[1].strftime("%H:%M")

    points = fleet.route_zone_points(trip.route_id)
    citizen_order = next((p["order"] for p in points if p["zone_id"] == zone.id), None)
    if citizen_order is None:
        return base

    progress = TripProgress.objects.filter(trip_id=trip.id).first()
    current = progress.current_zone_order if progress else None
    last = LastPosition.objects.filter(unit_id=trip.unit_id, trip_id=trip.id).first()

    status = derive_citizen_status(CitizenStatusInput(
        trip_status=trips.TripStatus(trip.status),
        current_zone_order=current,
        citizen_zone_order=citizen_order,
        last_signal_at=last.recorded_at if last else None,
        now=now,
        stale_after_seconds=settings.STALE_AFTER_SECONDS,
        approaching_within_zones=settings.APPROACHING_WITHIN_ZONES,
    ))
    base["status"] = status.value
    base["last_signal_at"] = last.recorded_at if last else None

    if status is CitizenStatus.IN_ZONE:
        base["eta_minutes"] = 0
    elif status in (CitizenStatus.ON_THE_WAY, CitizenStatus.APPROACHING):
        estimate = RouteProgressEta().estimate(EtaInput(
            citizen_zone_order=citizen_order, current_zone_order=current,
            average_minutes_per_zone=[p["avg_minutes"] for p in points], now=now,
        ))
        base["eta_minutes"] = estimate.minutes if estimate else None

    if trip.status in ("active", "paused"):
        base["unit"] = _public_unit(trip, last, now)
    return base


def trip_progress(trip) -> dict[str, Any]:
    """Avance de un recorrido por las zonas de su ruta: cuántas lleva y cuál sigue."""
    points = fleet.route_zone_points(trip.route_id)
    progress = TripProgress.objects.filter(trip_id=trip.id).first()
    current = progress.current_zone_order if progress else None
    done = 0 if current is None else current + 1
    next_zone = next((p["name"] for p in points if p["order"] == done), None)
    return {"zones_done": done, "zones_total": len(points), "next_zone_name": next_zone}


def list_active_units(now: datetime | None = None) -> list[dict[str, Any]]:
    """Unidades con recorrido abierto y su última posición. Nunca presenta una posición vieja como vigente."""
    now = now or timezone.now()
    open_trips = trips.open_trips()
    lasts = _last_positions([t.unit_id for t in open_trips])
    return [_public_unit(t, lasts.get(t.unit_id), now) for t in open_trips]


def admin_active_trips(now: datetime | None = None) -> dict[str, Any]:
    """Tablero de administración: recorridos de hoy con avance, señal e indicadores."""
    now = now or timezone.now()
    today = timezone.localdate(now)
    todays = {t.unit_id: t for t in trips.trips_on(today)}
    assignments = fleet.assignments_on(today)
    lasts = _last_positions(list(todays))
    progress = {p.trip_id: p for p in TripProgress.objects.filter(trip_id__in=[t.id for t in todays.values()])}

    rows = []
    for a in assignments:
        trip = todays.get(a.unit_id)
        total = len(fleet.route_zone_points(a.route_id))
        last = lasts.get(a.unit_id) if trip else None
        current = progress[trip.id].current_zone_order if trip and trip.id in progress else None
        rows.append({
            "unit_label": a.unit.label,
            "route_name": a.route.name,
            "operator_name": a.operator.display_name,
            "status": trip.status if trip else "unassigned_trip",
            "progress_done": 0 if current is None else current + 1,
            "progress_total": total,
            "last_signal_at": last.recorded_at if last else None,
            "signal": _signal(last.recorded_at, now) if last else None,
        })
    open_rows = [r for r in rows if r["status"] in ("active", "paused")]
    summary = {
        "active_trips": len(open_rows),
        "transmitting": sum(1 for r in open_rows if r["signal"] == "live"),
        "no_signal": sum(1 for r in open_rows if r["signal"] != "live"),
        "incidents_today": trips.incidents_count_on(today),
    }
    return {"summary": summary, "trips": rows}
