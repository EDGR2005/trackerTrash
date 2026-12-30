# Base de datos

Esta carpeta guarda el **esquema limpio** de la base de datos para tener trazabilidad: qué estructura tiene el sistema hoy y cómo ha cambiado.

| Archivo | Qué es |
|---|---|
| `schema.sql` | Estructura completa de PostgreSQL (tablas, claves, restricciones e índices). Sin datos. |
| `schema.sha256` | Huella del esquema. Si cambia, el esquema cambió. |
| `CHANGELOG.md` | Historial de cambios: qué se modificó, por qué y en qué migración. |
| `export_schema.sh` | Regenera `schema.sql` desde las migraciones, o comprueba que sigue al día. |

## De dónde sale el esquema

La fuente de verdad son los **modelos de Django** (`apps/api/modules/*/models.py`). Las migraciones de Django (`apps/api/modules/*/migrations/`) crean la base de datos real. `schema.sql` se **genera** a partir de ellas: se aplica una migración completa en una base temporal vacía, se vuelca solo la estructura y se limpia (sin comentarios de volcado, sin propietarios y sin marcas internas del servidor).

Por eso **no se edita a mano**. Si hay que cambiar la estructura, se cambia el modelo.

## Cómo hacer un cambio en la base de datos

1. Edita el modelo en `apps/api/modules/<módulo>/models.py`.
2. Genera la migración: `python manage.py makemigrations <módulo>`.
3. Revisa el archivo de migración que se creó.
4. Aplícala en desarrollo: `python manage.py migrate`.
5. Regenera el esquema: `database/export_schema.sh`.
6. Anota el cambio en `CHANGELOG.md`, con la fecha, el motivo y el nombre de la migración.
7. Haz commit de todo junto: modelo, migración, `schema.sql`, `schema.sha256` y `CHANGELOG.md`.

Antes de aplicar una migración en producción se respalda la base.

## Comprobar que no hay desvíos

```bash
database/export_schema.sh --check
```

Falla si `schema.sql` ya no coincide con lo que producen las migraciones, por ejemplo si alguien cambió un modelo y olvidó regenerar el esquema. Sirve como control antes de cada commit o en una integración continua.

## Requisitos

- PostgreSQL en marcha. En desarrollo: `docker compose up -d db` (puerto 5433).
- Herramientas cliente de PostgreSQL: `createdb`, `dropdb` y `pg_dump`.
- El entorno virtual de `apps/api` con las dependencias instaladas.

El script usa por defecto la base de desarrollo del `docker-compose.yml`. Para otra, define `PGHOST`, `PGPORT`, `PGUSER` y `PGPASSWORD`.

## Usar `schema.sql` directamente

Sirve para revisar la estructura o para crear una base vacía a mano:

```bash
createdb trackertrash_prueba
psql -v ON_ERROR_STOP=1 -d trackertrash_prueba -f database/schema.sql
```

Esto crea las tablas pero **no registra las migraciones aplicadas**. Para un ambiente real, el camino correcto es `python manage.py migrate`.

## Convenciones

- Nombres de tablas y columnas en inglés, en minúsculas y con guiones bajos (`route_zones`, `recorded_at`).
- Tablas en plural. Una clave primaria `id` numérica, salvo `last_positions` y `trip_progress`, cuya clave primaria es la relación con su unidad o recorrido.
- Fechas y horas con zona horaria (`timestamp with time zone`).
- Las reglas importantes se aplican también en la base de datos con restricciones, no solo en el código. Por ejemplo:
  - Una unidad no puede tener dos recorridos abiertos a la vez (`trip_one_open_per_unit`).
  - Una posición no se duplica si se reenvía un lote (`position_unique_trip_time`).
  - Las coordenadas deben estar en rango.
