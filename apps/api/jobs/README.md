# Tareas en segundo plano

Cada tarea es un comando de Django (`management/commands/` dentro de su módulo) que se ejecuta con
`python manage.py <comando>`. En el piloto las programa `cron` o un temporizador de `systemd` del servidor;
no hace falta una cola de tareas.

| Comando | Módulo | Frecuencia sugerida | Qué hace | Estado |
|---|---|---|---|---|
| `purge_old_positions --days N` | tracking | Diaria | Borra posiciones más viejas que N días (política de conservación del municipio). `--dry-run` solo cuenta | Hecho |
| `send_pending_notifications` | notifications | Cada minuto | Envía los avisos pendientes y limpia suscripciones caducadas | Fase 2 |

El tip del día no necesita tarea: se calcula con la fecha (`content/selectors.py`).

Ejemplo de `cron` (todos los días a las 3:00, conservando 90 días):

```
0 3 * * * cd /ruta/apps/api && .venv/bin/python manage.py purge_old_positions --days 90
```

Herramientas de desarrollo (solo con `DJANGO_DEBUG=true`, app `dev_tools`):
`seed_demo` crea datos de demostración y `simulate_trip` mueve un camión por la ruta.
