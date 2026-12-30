"""
Trazado de una ruta: el camino por las calles que sigue el camión.

Se guarda como un GeoJSON de tipo LineString: {"type": "LineString", "coordinates": [[lng, lat], ...]}.
GeoJSON usa el orden (longitud, latitud). Es el formato que exportan geojson.io, QGIS y casi cualquier herramienta
de mapas, así que el trazado se puede dibujar o importar desde cualquiera de ellas.

Reglas puras: no tocan Django ni la base de datos.
"""
from __future__ import annotations

import math
from typing import Any

from shared.geo import haversine_m

#: Un trazado más largo que esto pesa demasiado para enviarlo al mapa público en cada consulta.
MAX_POINTS = 3000
#: 6 decimales son unos 11 cm: de sobra para dibujar una calle.
DECIMALS = 6

Coordinate = tuple[float, float]  # (longitud, latitud), como en GeoJSON


class PathError(ValueError):
    """El trazado no es válido. El mensaje se muestra tal cual a quien lo envió."""


def _coordinate(raw: Any, index: int) -> Coordinate:
    if not isinstance(raw, (list, tuple)) or len(raw) < 2:
        raise PathError(f"El punto {index + 1} debe ser una pareja [longitud, latitud].")
    lng, lat = raw[0], raw[1]
    for value in (lng, lat):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise PathError(f"El punto {index + 1} tiene un valor que no es un número.")
    if not (-180 <= lng <= 180 and -90 <= lat <= 90):
        raise PathError(
            f"El punto {index + 1} está fuera de rango (longitud entre -180 y 180, latitud entre -90 y 90). "
            "Revisa que el orden sea [longitud, latitud]."
        )
    return round(float(lng), DECIMALS), round(float(lat), DECIMALS)


def _line_coordinates(data: Any) -> Any:
    """Saca la lista de coordenadas de un LineString, un Feature, un FeatureCollection o una lista simple."""
    if isinstance(data, list):
        return data
    if not isinstance(data, dict):
        raise PathError("El trazado debe ser un GeoJSON o una lista de coordenadas.")

    kind = data.get("type")
    if kind == "LineString":
        return data.get("coordinates")
    if kind == "Feature":
        geometry = data.get("geometry")
        if not isinstance(geometry, dict):
            raise PathError("El Feature no tiene geometría.")
        return _line_coordinates(geometry)
    if kind == "FeatureCollection":
        features = data.get("features")
        if not isinstance(features, list) or not features:
            raise PathError("El FeatureCollection no tiene elementos.")
        lines = [
            f for f in features
            if isinstance(f, dict) and isinstance(f.get("geometry"), dict) and f["geometry"].get("type") == "LineString"
        ]
        if len(lines) != 1:
            raise PathError(
                f"El archivo trae {len(lines)} líneas y se necesita exactamente una. Deja solo el trazado de esta ruta."
            )
        return lines[0]["geometry"].get("coordinates")
    if kind in ("MultiLineString", "Polygon", "MultiPolygon", "Point", "MultiPoint"):
        raise PathError(f"El tipo {kind} no sirve: el trazado debe ser una sola línea (LineString).")
    raise PathError("No se reconoce el formato. Usa un GeoJSON de tipo LineString, Feature o FeatureCollection.")


def parse_path(data: Any) -> list[Coordinate]:
    """
    Valida un trazado y lo normaliza: coordenadas redondeadas y sin puntos repetidos seguidos.
    Lanza `PathError` con un mensaje claro si algo no cumple.
    """
    raw = _line_coordinates(data)
    if not isinstance(raw, list):
        raise PathError("La línea no tiene coordenadas.")
    if len(raw) > MAX_POINTS * 2:  # no se procesa lo que de todos modos se va a rechazar
        raise PathError(f"El trazado tiene demasiados puntos (máximo {MAX_POINTS}).")

    points: list[Coordinate] = []
    for index, item in enumerate(raw):
        point = _coordinate(item, index)
        if not points or points[-1] != point:
            points.append(point)

    if len(points) < 2:
        raise PathError("El trazado necesita al menos 2 puntos distintos.")
    if len(points) > MAX_POINTS:
        raise PathError(f"El trazado tiene demasiados puntos ({len(points)}; máximo {MAX_POINTS}). Simplifícalo.")
    return points


def to_line_string(points: list[Coordinate]) -> dict[str, Any]:
    return {"type": "LineString", "coordinates": [[lng, lat] for lng, lat in points]}


def normalize(data: Any) -> dict[str, Any]:
    """Cualquier formato aceptado, convertido al LineString que se guarda."""
    return to_line_string(parse_path(data))


def length_m(points: list[Coordinate]) -> float:
    return sum(haversine_m(a[1], a[0], b[1], b[0]) for a, b in zip(points, points[1:]))
