"""
Bus de eventos en memoria, dentro del mismo proceso.

Desacopla módulos: quien publica no conoce a quien escucha. Los manejadores se
ejecutan en el mismo proceso que atendió la petición, así que funciona igual con
varios procesos de gunicorn. Si un manejador necesita trabajo lento (enviar un
aviso push), solo registra el pendiente en la base de datos y lo envía una tarea
en segundo plano.
"""
from __future__ import annotations

import logging
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
from typing import Callable, TypeVar

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class PositionReceived:
    trip_id: str
    unit_id: str
    lat: float
    lng: float
    recorded_at: datetime


@dataclass(frozen=True)
class TripStarted:
    trip_id: str
    route_id: str


@dataclass(frozen=True)
class TripFinished:
    trip_id: str
    route_id: str


@dataclass(frozen=True)
class TripZoneReached:
    trip_id: str
    route_id: str
    zone_id: str
    zone_order: int


E = TypeVar("E")


class EventBus:
    def __init__(self) -> None:
        self._handlers: dict[type, list[Callable]] = defaultdict(list)

    def on(self, event_type: type[E], handler: Callable[[E], None]) -> None:
        self._handlers[event_type].append(handler)

    def emit(self, event: object) -> None:
        """Un manejador que falla no impide que los demás reciban el evento."""
        for handler in list(self._handlers[type(event)]):
            try:
                handler(event)
            except Exception:  # noqa: BLE001
                logger.exception("Fallo en el manejador de %s", type(event).__name__)


bus = EventBus()
