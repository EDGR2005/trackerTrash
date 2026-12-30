from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q

from .domain.route_path import PathError, normalize


def validate_route_path(value):
    """Acepta un LineString, un Feature, un FeatureCollection con una línea, o una lista de [lng, lat]."""
    try:
        normalize(value)
    except PathError as exc:
        raise ValidationError(str(exc)) from exc


class Unit(models.Model):
    """Camión recolector. La etiqueta es lo que ve el público ("Unidad 03")."""

    label = models.CharField("etiqueta pública", max_length=50, unique=True)
    is_active = models.BooleanField("activa", default=True)

    class Meta:
        db_table = "units"
        verbose_name = "unidad"
        verbose_name_plural = "unidades"
        ordering = ["label"]

    def __str__(self) -> str:
        return self.label


class Route(models.Model):
    name = models.CharField("nombre", max_length=100, unique=True)
    is_active = models.BooleanField("activa", default=True)
    path = models.JSONField(
        "trazado", null=True, blank=True, validators=[validate_route_path],
        help_text="Camino por las calles, como GeoJSON (LineString con puntos [longitud, latitud]). "
                  "Se dibuja en el tablero de la interfaz; aquí se puede pegar un GeoJSON.",
    )

    class Meta:
        db_table = "routes"
        verbose_name = "ruta"
        verbose_name_plural = "rutas"
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if self.path is not None:
            self.path = normalize(self.path)  # siempre se guarda como LineString, sea cual sea el formato recibido
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return self.name


class Zone(models.Model):
    """Colonia o zona atendida. Con coordenadas se detecta cuándo llega el camión."""

    name = models.CharField("nombre", max_length=120)
    lat = models.FloatField("latitud", null=True, blank=True)
    lng = models.FloatField("longitud", null=True, blank=True)
    radius_m = models.PositiveIntegerField("radio de llegada (m)", default=300)
    is_active = models.BooleanField("activa", default=True)

    class Meta:
        db_table = "zones"
        verbose_name = "zona"
        verbose_name_plural = "zonas"
        ordering = ["name"]
        constraints = [
            models.CheckConstraint(
                name="zone_coordinates_both_or_none",
                condition=(Q(lat__isnull=True, lng__isnull=True) | Q(lat__isnull=False, lng__isnull=False)),
            ),
            models.CheckConstraint(
                name="zone_coordinates_in_range",
                condition=(Q(lat__isnull=True) | (Q(lat__gte=-90, lat__lte=90) & Q(lng__gte=-180, lng__lte=180))),
            ),
        ]

    def __str__(self) -> str:
        return self.name


class RouteZone(models.Model):
    """Zona dentro de una ruta. `stop_order` solo ordena: la posición real es su lugar en la lista."""

    route = models.ForeignKey(Route, on_delete=models.CASCADE, related_name="route_zones", verbose_name="ruta")
    zone = models.ForeignKey(Zone, on_delete=models.PROTECT, related_name="route_zones", verbose_name="zona")
    stop_order = models.PositiveIntegerField("orden")
    avg_minutes = models.DecimalField("minutos promedio", max_digits=5, decimal_places=1, default=5)

    class Meta:
        db_table = "route_zones"
        verbose_name = "zona de la ruta"
        verbose_name_plural = "zonas de la ruta"
        ordering = ["route", "stop_order"]
        constraints = [
            models.UniqueConstraint(fields=["route", "zone"], name="route_zone_unique_zone"),
            # Diferida: permite reordenar varias zonas dentro de una misma transacción.
            models.UniqueConstraint(fields=["route", "stop_order"], name="route_zone_unique_order",
                                    deferrable=models.Deferrable.DEFERRED),
            models.CheckConstraint(name="route_zone_minutes_positive", condition=Q(avg_minutes__gt=0)),
        ]

    def __str__(self) -> str:
        return f"{self.route} · {self.stop_order}. {self.zone}"


class Schedule(models.Model):
    """Ventana horaria de una ruta por día de la semana (lunes = 0)."""

    class Weekday(models.IntegerChoices):
        MONDAY = 0, "Lunes"
        TUESDAY = 1, "Martes"
        WEDNESDAY = 2, "Miércoles"
        THURSDAY = 3, "Jueves"
        FRIDAY = 4, "Viernes"
        SATURDAY = 5, "Sábado"
        SUNDAY = 6, "Domingo"

    route = models.ForeignKey(Route, on_delete=models.CASCADE, related_name="schedules", verbose_name="ruta")
    weekday = models.PositiveSmallIntegerField("día", choices=Weekday.choices)
    start_time = models.TimeField("inicio")
    end_time = models.TimeField("fin")

    class Meta:
        db_table = "schedules"
        verbose_name = "horario"
        verbose_name_plural = "horarios"
        ordering = ["route", "weekday"]
        constraints = [
            models.UniqueConstraint(fields=["route", "weekday"], name="schedule_unique_route_weekday"),
            models.CheckConstraint(name="schedule_end_after_start", condition=Q(end_time__gt=models.F("start_time"))),
        ]

    def __str__(self) -> str:
        return f"{self.route} · {self.get_weekday_display()} {self.start_time:%H:%M}-{self.end_time:%H:%M}"


class Assignment(models.Model):
    """Qué unidad y qué operador cubren qué ruta en una fecha."""

    route = models.ForeignKey(Route, on_delete=models.PROTECT, related_name="assignments", verbose_name="ruta")
    unit = models.ForeignKey(Unit, on_delete=models.PROTECT, related_name="assignments", verbose_name="unidad")
    operator = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="assignments",
        limit_choices_to={"role": "operator"}, verbose_name="operador",
    )
    date = models.DateField("fecha")

    class Meta:
        db_table = "assignments"
        verbose_name = "asignación"
        verbose_name_plural = "asignaciones"
        ordering = ["-date", "route"]
        constraints = [
            models.UniqueConstraint(fields=["unit", "date"], name="assignment_unique_unit_date"),
            models.UniqueConstraint(fields=["operator", "date"], name="assignment_unique_operator_date"),
        ]

    def __str__(self) -> str:
        return f"{self.date} · {self.route} · {self.unit} · {self.operator}"
