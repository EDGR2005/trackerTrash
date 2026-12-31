# Historial del esquema de la base de datos

Cada entrada corresponde a un cambio de estructura. Las más recientes van arriba.
Formato de versión: la del esquema, independiente de la versión de la aplicación.

## Sin cambio de esquema, 2026-12-30: tres roles
**Motivo.** Se agrega el rol de gestor (`manager`) y se quita el superusuario a los administradores.
**Migraciones.** `access.0004_manager_role` (solo cambia las opciones del campo `users.role`, sin cambio en la base) y `access.0005_apply_three_roles` (datos).
**Efecto en los datos.** Todas las cuentas quedan con `is_superuser` falso. Administradores y gestores quedan con `is_staff`; los operadores, sin acceso al panel.
**Esquema.** Sin cambios: `schema.sql` y `schema.sha256` siguen igual y `export_schema.sh --check` termina en OK. La versión del esquema se mantiene en 0.3.0.
## Esquema 0.3.0, 2026-12-17: trazado de las rutas

**Motivo.** Dibujar en el mapa público el camino por las calles que sigue el camión, además de los puntos de las zonas.

**Migración.** `fleet.0002_route_path`.

**Cambios.**

| Cambio | Tabla | Detalle |
|---|---|---|
| Columna nueva | `routes.path` | `jsonb`, admite nulo. Un GeoJSON de tipo LineString con puntos `[longitud, latitud]`. Nulo significa que la ruta todavía no tiene trazado |

**Validación.** No hay restricción en la base de datos: la forma del GeoJSON, los rangos de las coordenadas y el máximo de 3000 puntos se validan en la aplicación (`modules/fleet/domain/route_path.py`), tanto al guardar desde la API como desde el panel de Django.

**Tablas.** 25 en total, sin cambios en la cantidad.

**Huella.** Ver `schema.sha256`.

## Esquema 0.2.0, 2026-12-17: seguridad de las cuentas

**Motivo.** Gestión de cuentas y contraseñas: sesiones guardadas solo como huella, cambio obligatorio de contraseña y bloqueo temporal de cuentas.

**Migraciones.** `access.0002_account_security` (estructura) y `access.0003_apply_role_tiers` (datos, no cambia la estructura).

**Cambios.**

| Cambio | Tabla | Detalle |
|---|---|---|
| Tabla nueva | `auth_tokens` | Sesiones de la API. La clave primaria `key_hash` es la huella SHA-256 del token: el token en claro no se guarda. Reemplaza a `authtoken_token` de Django REST Framework, que guardaba el token en texto plano |
| Columna nueva | `users.must_change_password` | Obliga a cambiar la contraseña antes de usar la API. Las cuentas existentes quedan con el valor verdadero |
| Columna nueva | `users.failed_login_attempts` | Intentos fallidos seguidos |
| Columna nueva | `users.locked_until` | Hasta cuándo está bloqueada la cuenta, o nulo |
| Tabla eliminada | `authtoken_token` | La app `rest_framework.authtoken` ya no se usa. Las sesiones abiertas se pierden y hay que iniciar sesión de nuevo |

**Migración de datos.** `0003_apply_role_tiers` deja las cuentas con rol de administrador como `is_staff` e `is_superuser`, y las de operador sin acceso al panel. Corrige que un administrador entraba al panel de Django sin ver ninguna sección.

**Tablas.** 25 en total: 16 del proyecto (se añade `auth_tokens`) y 9 del framework (se quita `authtoken_token`).

**Huella.** Ver `schema.sha256`.

## Esquema 0.1.0, 2026-12-17: esquema inicial

**Motivo.** Primera versión de la base de datos para el MVP: flota, recorridos, seguimiento de posiciones y contenido ambiental.

**Migraciones.** `access.0001_initial`, `fleet.0001_initial`, `trips.0001_initial`, `tracking.0001_initial`, `content.0001_initial`. Además, las migraciones propias de Django (`auth`, `contenttypes`, `admin`, `sessions`, `authtoken`).

**Tablas del proyecto (15).**

| Tabla | Módulo | Contenido |
|---|---|---|
| `users` | Acceso | Operadores y administradores, con su rol |
| `units` | Flota | Camiones y su etiqueta pública |
| `routes` | Flota | Rutas |
| `zones` | Flota | Colonias o zonas, con coordenadas y radio de llegada |
| `route_zones` | Flota | Zonas de cada ruta, su orden y minutos promedio |
| `schedules` | Flota | Ventana horaria de cada ruta por día de la semana |
| `assignments` | Flota | Unidad y operador de cada ruta por fecha |
| `trips` | Recorridos | Un recorrido por unidad y día, con su estado |
| `incidents` | Recorridos | Incidencias reportadas durante un recorrido |
| `positions` | Seguimiento | Historial de posiciones |
| `last_positions` | Seguimiento | Última posición válida de cada unidad |
| `trip_progress` | Seguimiento | Última zona alcanzada por cada recorrido |
| `content_categories` | Contenido | Categorías de la guía de separación |
| `content_tips` | Contenido | Tips ambientales |
| `drop_off_points` | Contenido | Puntos de acopio |

**Tablas del framework (10).** `auth_group`, `auth_group_permissions`, `auth_permission`, `users_groups`, `users_user_permissions`, `authtoken_token`, `django_admin_log`, `django_content_type`, `django_migrations`, `django_session`.

**Restricciones destacadas.**
- `trip_one_open_per_unit`: una unidad no puede tener dos recorridos activos o en pausa a la vez.
- `trip_unique_unit_date`: un recorrido por unidad y día.
- `position_unique_trip_time`: reenviar un lote de posiciones no las duplica.
- `route_zone_unique_order`: el orden de las zonas es único dentro de la ruta. Es diferida para poder reordenar en una misma transacción.
- Comprobaciones de rango de latitud y longitud en `zones` y `positions`.

**Huella.** Ver `schema.sha256`.
