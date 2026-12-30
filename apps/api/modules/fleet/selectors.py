"""Consultas de lectura de Flota."""
from __future__ import annotations

from datetime import date, time
from typing import Any

from django.db.models import Count

from .domain.route_path import length_m, parse_path
from .models import Assignment, Route, RouteZone, Schedule, Zone


def search_zones(query: str = "", limit: int = 20) -> list[Zone]:
    qs = Zone.objects.filter(is_active=True)
    if query:
        qs = qs.filter(name__icontains=query)
    return list(qs.order_by("name")[:limit])


def get_active_zone(zone_id: int) -> Zone | None:
    return Zone.objects.filter(pk=zone_id, is_active=True).first()


def route_zone_points(route_id: int) -> list[dict[str, Any]]:
    """
    Zonas de la ruta en orden. `order` es la posición (0, 1, 2...) dentro de la lista,
    no el valor de `stop_order`, así los huecos en la numeración no afectan los cálculos.
    """
    rows = RouteZone.objects.filter(route_id=route_id).select_related("zone").order_by("stop_order", "id")
    return [
        {
            "order": index,
            "zone_id": rz.zone_id,
            "name": rz.zone.name,
            "lat": rz.zone.lat,
            "lng": rz.zone.lng,
            "radius_m": rz.zone.radius_m,
            "avg_minutes": float(rz.avg_minutes),
        }
        for index, rz in enumerate(rows)
    ]


def zone_order_in_route(route_id: int, zone_id: int) -> int | None:
    for point in route_zone_points(route_id):
        if point["zone_id"] == zone_id:
            return point["order"]
    return None


def schedule_window(route_id: int, weekday: int) -> tuple[time, time] | None:
    row = Schedule.objects.filter(route_id=route_id, weekday=weekday).first()
    return (row.start_time, row.end_time) if row else None


def assignment_for_operator(operator_id: int, on: date) -> Assignment | None:
    return (
        Assignment.objects.select_related("route", "unit").filter(operator_id=operator_id, date=on).first()
    )


def assignments_on(on: date) -> list[Assignment]:
    return list(Assignment.objects.select_related("route", "unit", "operator").filter(date=on).order_by("unit__label"))


def first_route_for_zone(zone_id: int) -> Route | None:
    """Ruta activa que pasa por la zona (la primera por nombre). Sirve para mostrar su horario."""
    return Route.objects.filter(is_active=True, route_zones__zone_id=zone_id).order_by("name").first()


def _path_stats(path: dict[str, Any] | None) -> dict[str, Any]:
    if not path:
        return {"path_points": 0, "path_length_m": 0}
    points = parse_path(path)
    return {"path_points": len(points), "path_length_m": round(length_m(points))}


def get_route(route_id: int) -> Route | None:
    return Route.objects.filter(pk=route_id).first()


def routes_overview() -> list[dict[str, Any]]:
    """Todas las rutas con cuántas zonas tienen y si ya tienen trazado."""
    rows = Route.objects.annotate(zones_count=Count("route_zones")).order_by("name")
    return [
        {"id": r.id, "name": r.name, "is_active": r.is_active, "zones_count": r.zones_count, **_path_stats(r.path)}
        for r in rows
    ]


def route_detail(route_id: int) -> dict[str, Any] | None:
    """Una ruta con sus zonas (para guiar el dibujo) y su trazado."""
    route = get_route(route_id)
    if route is None:
        return None
    zones = [
        {"order": z["order"], "zone_id": z["zone_id"], "name": z["name"], "lat": z["lat"], "lng": z["lng"]}
        for z in route_zone_points(route_id)
    ]
    return {"id": route.id, "name": route.name, "zones": zones, "path": route.path, **_path_stats(route.path)}
