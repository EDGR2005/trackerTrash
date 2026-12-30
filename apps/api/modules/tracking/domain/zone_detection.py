"""Detecta cuándo la unidad llega a una zona de su ruta a partir de sus coordenadas."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from shared.geo import haversine_m


@dataclass(frozen=True)
class ZoneRef:
    #: Posición de la zona dentro de la ruta (0, 1, 2...).
    order: int
    lat: float
    lng: float
    radius_m: float


def detect_zone_reached(
    lat: float, lng: float, zones: Sequence[ZoneRef], current_order: int | None
) -> int | None:
    """
    Devuelve la zona a la que acaba de llegar la unidad, o None.

    Solo cuentan las zonas posteriores a la última alcanzada: el avance nunca retrocede.
    Si el punto cae dentro de varias zonas, gana la más cercana a su centro.
    """
    floor = -1 if current_order is None else current_order
    best: tuple[float, int] | None = None
    for zone in zones:
        if zone.order <= floor:
            continue
        distance = haversine_m(lat, lng, zone.lat, zone.lng)
        if distance <= zone.radius_m and (best is None or distance < best[0]):
            best = (distance, zone.order)
    return None if best is None else best[1]
