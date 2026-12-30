"""Estimación de llegada. Strategy: cada método implementa el mismo contrato."""
from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime
from typing import Literal, Protocol, Sequence


@dataclass(frozen=True)
class EtaInput:
    #: Orden de la zona del ciudadano en la ruta.
    citizen_zone_order: int
    #: Última zona alcanzada, o None.
    current_zone_order: int | None
    #: Duración promedio por zona, en minutos, en orden de ruta.
    average_minutes_per_zone: Sequence[float]
    now: datetime


@dataclass(frozen=True)
class EtaResult:
    #: Minutos estimados hasta llegar. Siempre una estimación, nunca una promesa.
    minutes: int
    #: De dónde sale el dato, para poder explicarlo y medir su error en el piloto.
    method: Literal["route-progress", "historical"]


class EtaStrategy(Protocol):
    def estimate(self, data: EtaInput) -> EtaResult | None: ...


class RouteProgressEta:
    """Versión 1 (MVP): avance de la ruta y tiempos promedio por zona."""

    def estimate(self, data: EtaInput) -> EtaResult | None:
        start = (-1 if data.current_zone_order is None else data.current_zone_order) + 1
        if data.citizen_zone_order < start:
            return None  # ya pasó
        window = data.average_minutes_per_zone[start : data.citizen_zone_order + 1]
        return EtaResult(minutes=math.floor(sum(window) + 0.5), method="route-progress")


# Versión 2 (Fase 2): HistoricalEta, con datos de recorridos anteriores.
