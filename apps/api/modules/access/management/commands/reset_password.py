from django.core.management.base import BaseCommand, CommandError

from modules.access.models import User
from modules.access.services import reset_password_temporary


class Command(BaseCommand):
    help = (
        "Restablece la contraseña de una cuenta con una temporal. Sirve para las cuentas de administrador, "
        "que el panel de Django no puede restablecer."
    )

    def add_arguments(self, parser):
        parser.add_argument("username")

    def handle(self, *args, **options):
        user = User.objects.filter(username=options["username"]).first()
        if user is None:
            raise CommandError(f"No existe la cuenta {options['username']}.")
        password = reset_password_temporary(user)
        self.stdout.write(self.style.SUCCESS(f"Contraseña de {user.username} restablecida; sus sesiones se cerraron."))
        self.stdout.write(f"Contraseña temporal: {password}")
        self.stdout.write("Se muestra una sola vez. Deberá cambiarla al entrar.")
