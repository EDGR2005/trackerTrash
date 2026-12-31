"""Datos de demostración para desarrollo. Se niega a correr con DJANGO_DEBUG=false."""
from __future__ import annotations

import secrets
from datetime import time

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from modules.access.models import User
from modules.content.models import ContentCategory, ContentTip, DropOffPoint
from modules.fleet.models import Assignment, Route, RouteZone, Schedule, Unit, Zone

ZONES = ["Col. Centro", "Col. Jardines", "Col. Las Flores", "Col. Reforma", "Col. San José", "Col. Villas"]
START_LAT, START_LNG = 20.5880, -100.3900  # punto ficticio de partida
STEP_LAT, STEP_LNG = 0.0040, 0.0020  # unos 490 m entre zonas

CATEGORIES = [
    ("Orgánica", "organica", "green", "Restos de comida, cáscaras, café, hojas y pasto.", "Cáscaras\nRestos de comida\nCafé\nHojas y pasto"),
    ("Reciclable", "reciclable", "blue", "Papel, cartón, vidrio, latas y plásticos limpios.", "Papel y cartón\nVidrio\nLatas\nPlásticos limpios y secos"),
    ("No reciclable", "no-reciclable", "yellow", "Papel sanitario, pañales, unicel y envolturas sucias.", "Papel sanitario\nPañales\nUnicel\nEnvolturas sucias"),
    ("Especial / peligrosa", "especial", "red", "Pilas, aceite, medicinas, electrónicos y focos.", "Pilas\nAceite usado\nMedicinas caducas\nElectrónicos\nFocos"),
]
TIPS = [
    ("Enjuaga tus envases", "Enjuaga tus envases antes de reciclarlos: un solo envase sucio puede echar a perder todo el lote.", "home", "♻"),
    ("Haz composta en casa", "Convierte los restos de comida en abono para tus plantas.", "compost", "🌱"),
    ("Lleva tu propia bolsa", "Evita las bolsas de un solo uso al hacer tus compras.", "shopping", "🛍"),
    ("No tires aceite al drenaje", "Guárdalo en una botella y llévalo a un centro de acopio.", "water", "💧"),
]
POINTS = [
    ("Centro de acopio municipal", "Av. Principal 100 (dato de ejemplo)", "Pilas, aceite, electrónicos"),
    ("Mercado Jardines", "Calle Jardín 25 (dato de ejemplo)", "Pilas y aceite"),
]


class Command(BaseCommand):
    help = "Crea datos de demostración (usuarios, ruta, zonas, contenido). Solo para desarrollo."

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("seed_demo solo corre con DJANGO_DEBUG=true")

        admin, admin_pw = self._user("admin", User.Role.ADMIN, "Admin", "Municipio")
        manager, manager_pw = self._user("gestor1", User.Role.MANAGER, "Marta", "Gómez")
        operator, operator_pw = self._user("operador1", User.Role.OPERATOR, "Pedro", "Ramírez")
        unit, _ = Unit.objects.get_or_create(label="Unidad 03")
        Unit.objects.get_or_create(label="Unidad 01")
        route, _ = Route.objects.get_or_create(name="Centro-Norte")

        for index, name in enumerate(ZONES):
            zone, _ = Zone.objects.get_or_create(
                name=name,
                defaults={"lat": round(START_LAT + STEP_LAT * index, 6), "lng": round(START_LNG + STEP_LNG * index, 6),
                          "radius_m": 250},
            )
            RouteZone.objects.get_or_create(route=route, zone=zone, defaults={"stop_order": index + 1, "avg_minutes": 6})

        for weekday in range(0, 6):
            Schedule.objects.get_or_create(route=route, weekday=weekday,
                                           defaults={"start_time": time(8, 0), "end_time": time(10, 0)})
        Assignment.objects.get_or_create(date=timezone.localdate(), unit=unit,
                                         defaults={"route": route, "operator": operator})

        for order, (name, slug, color, desc, examples) in enumerate(CATEGORIES):
            ContentCategory.objects.get_or_create(slug=slug, defaults={
                "name": name, "color": color, "description": desc, "examples": examples, "sort_order": order})
        for title, body, topic, icon in TIPS:
            ContentTip.objects.get_or_create(title=title, defaults={"body": body, "topic": topic, "icon": icon})
        for name, address, accepts in POINTS:
            DropOffPoint.objects.get_or_create(name=name, defaults={"address": address, "accepts": accepts})

        self.stdout.write(self.style.SUCCESS("Datos de demostración listos."))
        for user, password in ((admin, admin_pw), (manager, manager_pw), (operator, operator_pw)):
            if password:
                self.stdout.write(f"  {user.role:9} usuario: {user.username:10} contraseña: {password}")
            else:
                self.stdout.write(f"  {user.role:9} usuario: {user.username:10} (ya existía; contraseña sin cambios)")

    def _user(self, username: str, role: str, first: str, last: str):
        user = User.objects.filter(username=username).first()
        if user:
            return user, None
        password = secrets.token_urlsafe(9)
        # Solo desarrollo: no se obliga a cambiar la contraseña para poder probar la API directamente.
        user = User.objects.create_user(username=username, password=password, role=role, first_name=first,
                                        last_name=last, must_change_password=False)
        return user, password
