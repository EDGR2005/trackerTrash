from django.conf import settings
from django.db import models
from django.db.models import Q

from .domain.trip_state import TripStatus

STATUS_LABELS = {
    TripStatus.SCHEDULED: "Programado",
    TripStatus.ACTIVE: "Activo",
    TripStatus.PAUSED: "En pausa",
    TripStatus.FINISHED: "Finalizado",
    TripStatus.CANCELLED: "Cancelado",
}


class Trip(models.Model):
    """Un recorrido de una unidad en una fecha. Solo puede haber uno por unidad y día."""

    route = models.ForeignKey("fleet.Route", on_delete=models.PROTECT, related_name="trips", verbose_name="ruta")
    unit = models.ForeignKey("fleet.Unit", on_delete=models.PROTECT, related_name="trips", verbose_name="unidad")
    operator = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="trips", verbose_name="operador"
    )
    date = models.DateField("fecha")
    status = models.CharField(
        "estado", max_length=16, default=TripStatus.SCHEDULED.value,
        choices=[(s.value, STATUS_LABELS[s]) for s in TripStatus],
    )
    started_at = models.DateTimeField("inicio", null=True, blank=True)
    finished_at = models.DateTimeField("fin", null=True, blank=True)
    created_at = models.DateTimeField("creado", auto_now_add=True)

    class Meta:
        db_table = "trips"
        verbose_name = "recorrido"
        verbose_name_plural = "recorridos"
        ordering = ["-date", "unit"]
        indexes = [models.Index(fields=["date", "status"], name="trips_date_status_idx")]
        constraints = [
            models.UniqueConstraint(fields=["unit", "date"], name="trip_unique_unit_date"),
            # Una unidad no puede tener dos recorridos abiertos a la vez.
            models.UniqueConstraint(
                fields=["unit"], condition=Q(status__in=["active", "paused"]), name="trip_one_open_per_unit"
            ),
            models.CheckConstraint(
                name="trip_finished_after_started",
                condition=Q(finished_at__isnull=True) | Q(started_at__isnull=True) | Q(finished_at__gte=models.F("started_at")),
            ),
        ]

    def __str__(self) -> str:
        return f"{self.date} · {self.unit} · {self.route} · {self.get_status_display()}"


class Incident(models.Model):
    class Kind(models.TextChoices):
        BREAKDOWN = "breakdown", "Falla del camión"
        BLOCKED = "blocked", "Calle bloqueada"
        TRAFFIC = "traffic", "Tráfico"
        WEATHER = "weather", "Clima"
        OTHER = "other", "Otra"

    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name="incidents", verbose_name="recorrido")
    kind = models.CharField("tipo", max_length=16, choices=Kind.choices)
    note = models.TextField("nota", blank=True, max_length=500)
    created_at = models.DateTimeField("hora", auto_now_add=True)

    class Meta:
        db_table = "incidents"
        verbose_name = "incidencia"
        verbose_name_plural = "incidencias"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.get_kind_display()} · {self.trip}"
