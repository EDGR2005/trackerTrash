from django.apps import AppConfig


class AccessConfig(AppConfig):
    name = "modules.access"
    label = "access"
    verbose_name = "Acceso"

    def ready(self) -> None:
        from . import schema  # noqa: F401  (registra la extensión del esquema)
