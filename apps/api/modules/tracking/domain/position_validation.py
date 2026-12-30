"""Rechaza posiciones imposibles antes de que contaminen el mapa."""
from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class RawPosition:
    lat: float
    lng: float
    recorded_at: datetime


@dataclass(frozen=True)
class PositionLimits:
    now: datetime
    #: Posiciones más viejas que esto se descartan (reloj mal puesto, datos atrasados).
    max_age_seconds: float
    #: Tolerancia por relojes ligeramente adelantados.
    max_future_seconds: float


def is_acceptable_position(p: RawPosition, limits: PositionLimits) -> bool:
    if not (math.isfinite(p.lat) and math.isfinite(p.lng)):
        return False
    if not (-90 <= p.lat <= 90 and -180 <= p.lng <= 180):
        return False
    age_seconds = (limits.now - p.recorded_at).total_seconds()
    if age_seconds > limits.max_age_seconds:
        return False
    if age_seconds < -limits.max_future_seconds:
        return False
    return True
