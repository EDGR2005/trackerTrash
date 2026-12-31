# Módulo Acceso

Cuentas del personal (administrador, gestor y operador) y el inicio de sesión. La ciudadanía no tiene cuentas.

## Responsabilidades

- Iniciar y cerrar sesión; el token se guarda solo como huella y vence a las 12 horas
- Cambio de contraseña y contraseñas temporales con cambio obligatorio
- Bloqueo temporal de cuentas tras 5 intentos fallidos (API y `/admin/login/`)
- Restablecer contraseñas y desbloquear cuentas desde el panel de Django (administrador) o la consola
- Autorizar por rol (administrador, gestor, operador), en la API y en el panel de Django

## Depende de

Ninguna.

## Tablas propias

`users`, `auth_tokens`

## Archivos

```
access/
  apps.py            # configuración de la app Django
  models.py          # tablas (ORM de Django)
  admin.py           # panel de administración de Django
  services.py        # casos de uso que escriben o cambian estado
  serializers.py     # validación y forma de la entrada y la salida
  views.py           # endpoints HTTP (en Django, "views" son controladores, no pantallas)
  urls.py            # rutas del módulo
  public.py          # lo único que otros módulos pueden importar
  schema.py          # descripción de la autenticación en el esquema OpenAPI
  migrations/        # las genera Django
  permissions.py     # permisos por rol
  authentication.py  # autenticación por token con vencimiento
```

## Reglas

- Otros módulos importan solo desde `public.py`. Los tipos puros de `domain/` (enumeraciones y clases de datos sin Django) también pueden importarse.
- Se permiten claves foráneas hacia modelos de otro módulo, para mantener la integridad de los datos. No se consultan ni se modifican sus tablas directamente: se pide por su servicio o selector.
- El endpoint (`views.py`) no tiene lógica de negocio: valida con el serializador y llama al servicio.

## Roles

- `admin`: cuentas de gestores y operadores en el panel de Django; ve el tablero en solo lectura.
- `manager`: rutas, trazado, zonas, horarios, unidades, asignaciones y contenido; ve el tablero.
- `operator`: su recorrido, solo por la API.

Ninguno es superusuario. `admin_roles.RoleScopedAdmin` reparte el panel por rol y cada `ModelAdmin` declara quién lo ve y quién lo cambia. Las cuentas de administrador se crean con `manage.py create_admin` y se recuperan con `manage.py reset_password`. Permisos de la API: `permissions.py` (`IsOperator`, `IsManager`, `IsAdminRole`, `IsManagerOrAdmin`).
