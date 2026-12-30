"""Migración de datos: aplica a las cuentas existentes los dos niveles de rol.

Administrador: entra al panel de Django con todos los permisos (is_staff e is_superuser).
Operador: nunca entra al panel (is_staff falso).
No cambia la estructura de la base de datos.
"""
from django.db import migrations


def apply_role_tiers(apps, schema_editor):
    User = apps.get_model("access", "User")
    User.objects.filter(role="admin").update(is_staff=True, is_superuser=True)
    User.objects.filter(role="operator").update(is_staff=False, is_superuser=False)


class Migration(migrations.Migration):
    dependencies = [
        ("access", "0002_account_security"),
    ]

    operations = [
        # Sin marcha atrás: los permisos anteriores no se pueden reconstruir.
        migrations.RunPython(apply_role_tiers, migrations.RunPython.noop),
    ]
