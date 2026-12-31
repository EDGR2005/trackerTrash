from django.core.management.base import BaseCommand, CommandError

from modules.access.models import User
from modules.access.services import generate_temporary_password


class Command(BaseCommand):
    help = "Crea una cuenta de administrador. Es la única forma de crearlas: el panel de Django no puede."

    def add_arguments(self, parser):
        parser.add_argument("username")
        parser.add_argument("--first-name", default="")
        parser.add_argument("--last-name", default="")

    def handle(self, *args, **options):
        username = options["username"]
        if User.objects.filter(username=username).exists():
            raise CommandError(f"Ya existe una cuenta llamada {username}.")
        password = generate_temporary_password()
        User.objects.create_user(
            username=username, password=password, role=User.Role.ADMIN, must_change_password=True,
            first_name=options["first_name"], last_name=options["last_name"],
        )
        self.stdout.write(self.style.SUCCESS(f"Administrador {username} creado."))
        self.stdout.write(f"Contraseña temporal: {password}")
        self.stdout.write("Se muestra una sola vez. Deberá cambiarla al entrar.")
