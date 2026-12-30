# Módulo Avisos (Fase 2)

Notificaciones web push por colonia, sin registro.

## Responsabilidades

- Guardar suscripciones anónimas ligadas a una zona
- Escuchar eventos de Seguimiento
- Registrar avisos pendientes; una tarea los envía y limpia suscripciones caducadas

## Depende de

Escucha eventos; nadie la llama directamente.

## Tablas propias

`push_subscriptions`, `pending_notifications`

## Archivos previstos (Fase 2, aún no existen)

```
notifications/
  apps.py            # configuración de la app Django
  models.py          # tablas (ORM de Django)
  services.py        # casos de uso que escriben o cambian estado
  selectors.py       # consultas de lectura
  serializers.py     # validación y forma de la entrada y la salida
  views.py           # endpoints HTTP (en Django, "views" son controladores, no pantallas)
  urls.py
  public.py          # lo único que otros módulos pueden importar
  domain/            # reglas puras, sin Django ni base de datos
  migrations/        # las genera Django
  management/commands/   # tareas en segundo plano de este módulo
  tests/
```

## Reglas

- Otros módulos importan solo desde `public.py`. Los tipos puros de `domain/` (enumeraciones y clases de datos sin Django) también pueden importarse.
- Se permiten claves foráneas hacia modelos de otro módulo, para mantener la integridad de los datos. No se consultan ni se modifican sus tablas directamente: se pide por su servicio o selector.
- El endpoint (`views.py`) no tiene lógica de negocio: valida con el serializador y llama al servicio.
