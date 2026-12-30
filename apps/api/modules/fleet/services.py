"""Casos de uso de Flota."""
from __future__ import annotations

from typing import Any

from shared.errors import AppError

from . import selectors
from .domain.route_path import PathError, normalize
from .models import Route


def set_route_path(route_id: int, data: Any) -> dict[str, Any]:
    """
    Guarda el trazado de una ruta, o lo borra si `data` es None.
    Acepta un LineString, un Feature, un FeatureCollection con una sola línea o una lista de [lng, lat].
    """
    route = Route.objects.filter(pk=route_id).first()
    if route is None:
        raise AppError("La ruta no existe", "not_found")
    try:
        route.path = None if data is None else normalize(data)
    except PathError as exc:
        raise AppError(str(exc), "validation") from exc
    route.save(update_fields=["path"])
    return selectors.route_detail(route_id)  # type: ignore[return-value]
