"""Migración de datos: pasa las cuentas existentes al reparto de tres roles.
Ningún rol es superusuario: el panel de Django reparte los permisos según el rol.
Administradores y gestores entran al panel (is_staff); los operadores no.
No cambia la estructura de la base de datos.
"""

from django.db import migrations


def apply_three_roles(apps, schema_editor):
    User = apps.get_model("access", "User")
    User.objects.update(is_superuser=False)
    User.objects.filter(role__in=["admin", "manager"]).update(is_staff=True)
    User.objects.filter(role="operator").update(is_staff=False)


class Migration(migrations.Migration):
    dependencies = [
        ("access", "0004_manager_role"),
    ]

    operations = [
        # Sin marcha atrás: los permisos anteriores no se pueden reconstruir.
        migrations.RunPython(apply_three_roles, migrations.RunPython.noop),
    ]
