"""Simula un camión recorriendo la ruta de demostración, para ver el sistema funcionando."""
from __future__ import annotations

import time

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from modules.access.models import User
from modules.fleet import public as fleet
from modules.tracking.public import get_zone_status, ingest_positions
from modules.trips import services as trip_services
from modules.trips.models import Trip
from shared.errors import AppError


class Command(BaseCommand):
    help = "Mueve la unidad por las zonas de la ruta asignada y muestra el estado de una zona. Solo para desarrollo."

    def add_arguments(self, parser):
        parser.add_argument("--operator", default="operador1")
        parser.add_argument("--interval", type=float, default=2.0, help="Segundos entre posiciones")
        parser.add_argument("--steps", type=int, default=4, help="Posiciones entre una zona y la siguiente")
        parser.add_argument("--watch-zone", type=int, default=-1,
                            help="Posición (0, 1, 2...) de la zona a vigilar. Por defecto, la última")
        parser.add_argument("--reset", action="store_true", help="Borra el recorrido de hoy de la unidad y empieza de nuevo")
        parser.add_argument("--no-finish", action="store_true", help="No finaliza el recorrido al terminar")

    def handle(self, *args, **opts):
        if not settings.DEBUG:
            raise CommandError("simulate_trip solo corre con DJANGO_DEBUG=true")
        operator = User.objects.filter(username=opts["operator"], role=User.Role.OPERATOR).first()
        if operator is None:
            raise CommandError("No existe ese operador. Ejecuta primero: python manage.py seed_demo")

        today = timezone.localdate()
        assignment = fleet.assignment_for_operator(operator.id, today)
        if assignment is None:
            raise CommandError("El operador no tiene asignación para hoy. Ejecuta: python manage.py seed_demo")
        if opts["reset"]:
            Trip.objects.filter(unit=assignment.unit, date=today).delete()

        points = [z for z in fleet.route_zone_points(assignment.route_id) if z["lat"] is not None]
        if len(points) < 2:
            raise CommandError("La ruta necesita al menos dos zonas con coordenadas")
        watch = points[opts["watch_zone"]]
        zone = fleet.get_active_zone(watch["zone_id"])

        try:
            trip = trip_services.start_today_trip(operator)
        except AppError as exc:
            raise CommandError(f"{exc}. Usa --reset para empezar de nuevo.") from exc
        self.stdout.write(f"Recorrido {trip.id} activo: {assignment.unit.label} en {assignment.route.name}")
        self.stdout.write(f"Vigilando la zona: {zone.name}\n")

        path = [(points[0]["lat"] - 0.003, points[0]["lng"] - 0.0015)] + [(p["lat"], p["lng"]) for p in points]
        steps = max(opts["steps"], 1)
        for (lat1, lng1), (lat2, lng2) in zip(path, path[1:]):
            for step in range(steps):
                f = step / steps
                result = ingest_positions(
                    trip.id, operator,
                    [{"lat": lat1 + (lat2 - lat1) * f, "lng": lng1 + (lng2 - lng1) * f, "recorded_at": timezone.now()}],
                )
                st = get_zone_status(zone)
                eta = "-" if st["eta_minutes"] is None else f"{st['eta_minutes']} min"
                self.stdout.write(f"  aceptadas={result.accepted}  estado de la zona: {st['status']:12} llegada: {eta}")
                if opts["interval"] > 0:
                    time.sleep(opts["interval"])
        last = path[-1]
        ingest_positions(trip.id, operator, [{"lat": last[0], "lng": last[1], "recorded_at": timezone.now()}])
        st = get_zone_status(zone)
        self.stdout.write(f"  llegó al final. Estado de la zona: {st['status']}")

        if not opts["no_finish"]:
            trip_services.finish_trip(trip.id, operator)
            self.stdout.write(f"Recorrido finalizado. Estado de la zona ahora: {get_zone_status(zone)['status']}")
