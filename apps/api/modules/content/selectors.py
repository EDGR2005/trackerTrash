"""Consultas de lectura de Contenido ambiental."""
from __future__ import annotations

from datetime import date

from .models import ContentCategory, ContentTip, DropOffPoint


def guide() -> list[ContentCategory]:
    return list(ContentCategory.objects.filter(is_active=True))


def tips(topic: str | None = None) -> list[ContentTip]:
    qs = ContentTip.objects.filter(is_active=True)
    if topic:
        qs = qs.filter(topic=topic)
    return list(qs)


def tip_of_the_day(on: date) -> ContentTip | None:
    """
    Cambia cada día y es el mismo para todos. Se calcula con la fecha, así no hace falta
    una tarea programada ni guardar nada: el tip de hoy es el que toca por turno.
    """
    active = list(ContentTip.objects.filter(is_active=True).order_by("id"))
    if not active:
        return None
    return active[on.toordinal() % len(active)]


def drop_off_points() -> list[DropOffPoint]:
    return list(DropOffPoint.objects.filter(is_active=True))
