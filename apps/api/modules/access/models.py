from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Cuenta del personal. La ciudadanía no tiene cuentas.
    Tres roles: el operador solo usa la API desde el camión; el gestor define rutas, zonas, horarios y contenido;
    el administrador da de alta y baja las cuentas de gestores y operadores. Ninguno es superusuario de Django:
    el panel reparte los permisos según el rol (ver `admin_roles.py`).
    """

    class Role(models.TextChoices):
        OPERATOR = "operator", "Operador"
        MANAGER = "manager", "Gestor"
        ADMIN = "admin", "Administrador"

    role = models.CharField("rol", max_length=16, choices=Role.choices, default=Role.OPERATOR)
    must_change_password = models.BooleanField(
        "debe cambiar la contraseña", default=True,
        help_text="Mientras esté activo, la API solo permite cambiar la contraseña o cerrar sesión.",
    )
    failed_login_attempts = models.PositiveSmallIntegerField("intentos fallidos seguidos", default=0)
    locked_until = models.DateTimeField(
        "bloqueada hasta", null=True, blank=True,
        help_text="Bloqueo temporal por demasiados intentos fallidos. Vacíalo para desbloquear.",
    )

    class Meta:
        db_table = "users"
        verbose_name = "usuario"
        verbose_name_plural = "usuarios"

    def save(self, *args, **kwargs):
        if self.is_superuser:
            self.role = self.Role.ADMIN  # `createsuperuser` crea un administrador, no un superusuario
        self.is_staff = self.role in (self.Role.ADMIN, self.Role.MANAGER)  # solo ellos entran al panel
        self.is_superuser = False
        super().save(*args, **kwargs)

    @property
    def display_name(self) -> str:
        return self.get_full_name() or self.username


class AuthToken(models.Model):
    """
    Sesión de la API. Solo se guarda la huella (SHA-256) del token: quien lea la base de datos no puede usarlo.
    El token en claro se entrega una única vez, al iniciar sesión.
    """

    key_hash = models.CharField("huella del token", max_length=64, primary_key=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="auth_tokens",
                             verbose_name="usuario")
    created = models.DateTimeField("creado", auto_now_add=True)

    class Meta:
        db_table = "auth_tokens"
        verbose_name = "sesión de la API"
        verbose_name_plural = "sesiones de la API"
