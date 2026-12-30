"""Política de conservación: borra el historial de posiciones más viejo que un plazo."""
from datetime import timedelta

from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from modules.tracking.models import Position

BATCH = 10_000


class Command(BaseCommand):
    help = "Borra las posiciones más viejas que N días. El plazo lo define el municipio."

    def add_arguments(self, parser):
        parser.add_argument("--days", type=int, required=True, help="Se conservan los últimos N días")
        parser.add_argument("--dry-run", action="store_true", help="Solo cuenta, no borra")

    def handle(self, *args, **opts):
        days = opts["days"]
        if days < 1:
            raise CommandError("--days debe ser al menos 1")
        cutoff = timezone.now() - timedelta(days=days)
        old = Position.objects.filter(recorded_at__lt=cutoff)
        total = old.count()
        if opts["dry_run"]:
            self.stdout.write(f"{total} posiciones anteriores a {cutoff:%Y-%m-%d %H:%M} (no se borró nada)")
            return
        deleted = 0
        while True:  # por lotes, para no cargar todo en memoria ni bloquear la tabla
            ids = list(old.values_list("pk", flat=True)[:BATCH])
            if not ids:
                break
            deleted += Position.objects.filter(pk__in=ids).delete()[0]
        self.stdout.write(self.style.SUCCESS(f"{deleted} posiciones borradas (anteriores a {cutoff:%Y-%m-%d %H:%M})"))
