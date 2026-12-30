from django.db import models
from django.db.models import Q


class Position(models.Model):
    """Historial de posiciones. Se guarda cuándo se tomó (`recorded_at`) y cuándo llegó (`received_at`)."""

    trip = models.ForeignKey("trips.Trip", on_delete=models.CASCADE, related_name="positions", verbose_name="recorrido")
    lat = models.FloatField("latitud")
    lng = models.FloatField("longitud")
    accuracy_m = models.FloatField("precisión (m)", null=True, blank=True)
    recorded_at = models.DateTimeField("tomada")
    received_at = models.DateTimeField("recibida", auto_now_add=True)

    class Meta:
        db_table = "positions"
        verbose_name = "posición"
        verbose_name_plural = "posiciones"
        ordering = ["trip", "recorded_at"]
        indexes = [models.Index(fields=["recorded_at"], name="positions_recorded_at_idx")]
        constraints = [
            # Reenviar un lote no duplica posiciones.
            models.UniqueConstraint(fields=["trip", "recorded_at"], name="position_unique_trip_time"),
            models.CheckConstraint(
                name="position_in_range",
                condition=Q(lat__gte=-90, lat__lte=90, lng__gte=-180, lng__lte=180),
            ),
        ]


class LastPosition(models.Model):
    """Una fila por unidad con su última posición válida. De aquí lee el mapa público."""

    unit = models.OneToOneField("fleet.Unit", on_delete=models.CASCADE, primary_key=True,
                                related_name="last_position", verbose_name="unidad")
    trip = models.ForeignKey("trips.Trip", on_delete=models.CASCADE, related_name="+", verbose_name="recorrido")
    lat = models.FloatField("latitud")
    lng = models.FloatField("longitud")
    recorded_at = models.DateTimeField("tomada")
    received_at = models.DateTimeField("recibida")

    class Meta:
        db_table = "last_positions"
        verbose_name = "última posición"
        verbose_name_plural = "últimas posiciones"


class TripProgress(models.Model):
    """Última zona alcanzada por el recorrido (posición dentro de la ruta). Nula si aún no llega a ninguna."""

    trip = models.OneToOneField("trips.Trip", on_delete=models.CASCADE, primary_key=True,
                                related_name="progress", verbose_name="recorrido")
    current_zone_order = models.PositiveIntegerField("última zona alcanzada", null=True, blank=True)
    updated_at = models.DateTimeField("actualizado", auto_now=True)

    class Meta:
        db_table = "trip_progress"
        verbose_name = "avance del recorrido"
        verbose_name_plural = "avance de los recorridos"
