from django.db import models
from django.db.models import Q


class ContentCategory(models.Model):
    """Categoría de residuos de la guía de separación."""

    class Color(models.TextChoices):
        GREEN = "green", "Verde"
        BLUE = "blue", "Azul"
        YELLOW = "yellow", "Amarillo"
        RED = "red", "Rojo"

    name = models.CharField("nombre", max_length=60)
    slug = models.SlugField("identificador", unique=True)
    color = models.CharField("color", max_length=10, choices=Color.choices)
    description = models.CharField("descripción corta", max_length=200)
    examples = models.TextField("ejemplos", blank=True, help_text="Uno por línea")
    sort_order = models.PositiveSmallIntegerField("orden", default=0)
    is_active = models.BooleanField("activa", default=True)

    class Meta:
        db_table = "content_categories"
        verbose_name = "categoría de residuos"
        verbose_name_plural = "categorías de residuos"
        ordering = ["sort_order", "name"]

    def __str__(self) -> str:
        return self.name


class ContentTip(models.Model):
    class Topic(models.TextChoices):
        HOME = "home", "Hogar"
        WATER = "water", "Agua"
        SHOPPING = "shopping", "Compras"
        COMPOST = "compost", "Composta"
        OTHER = "other", "Otro"

    title = models.CharField("título", max_length=120)
    body = models.TextField("texto", max_length=500)
    topic = models.CharField("tema", max_length=10, choices=Topic.choices, default=Topic.OTHER)
    icon = models.CharField("ícono (emoji)", max_length=8, blank=True)
    is_active = models.BooleanField("activo", default=True)

    class Meta:
        db_table = "content_tips"
        verbose_name = "tip ambiental"
        verbose_name_plural = "tips ambientales"
        ordering = ["id"]

    def __str__(self) -> str:
        return self.title


class DropOffPoint(models.Model):
    """Punto de acopio de residuos especiales."""

    name = models.CharField("nombre", max_length=120)
    address = models.CharField("dirección", max_length=200)
    accepts = models.CharField("qué recibe", max_length=200, help_text="Por ejemplo: pilas, aceite, electrónicos")
    lat = models.FloatField("latitud", null=True, blank=True)
    lng = models.FloatField("longitud", null=True, blank=True)
    is_active = models.BooleanField("activo", default=True)

    class Meta:
        db_table = "drop_off_points"
        verbose_name = "punto de acopio"
        verbose_name_plural = "puntos de acopio"
        ordering = ["name"]
        constraints = [
            models.CheckConstraint(
                name="dropoff_coordinates_both_or_none",
                condition=(Q(lat__isnull=True, lng__isnull=True) | Q(lat__isnull=False, lng__isnull=False)),
            ),
        ]

    def __str__(self) -> str:
        return self.name
