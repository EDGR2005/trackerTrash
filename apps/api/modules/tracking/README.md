# Módulo Seguimiento

Recibe posiciones, guarda la última de cada unidad, calcula estado y estimación.

## Responsabilidades

- Validar y guardar posiciones (en lote)
- Mantener la última posición por unidad
- Detectar la zona alcanzada
- Calcular estado del ciudadano y estimación
- Publicar `PositionReceived` y `TripZoneReached`

## Depende de

Recorridos, Flota.

## Tablas propias

`positions`, `last_positions`

## Archivos

```
tracking/
  apps.py         # configuración de la app Django
  models.py       # tablas (ORM de Django)
  admin.py        # panel de administración de Django
  services.py     # casos de uso que escriben o cambian estado
  selectors.py    # consultas de lectura
  serializers.py  # validación y forma de la entrada y la salida
  views.py        # endpoints HTTP (en Django, "views" son controladores, no pantallas)
  urls.py         # rutas del módulo
  public.py       # lo único que otros módulos pueden importar
  domain/         # reglas puras, sin Django ni base de datos
  management/     # tareas en segundo plano (comandos de Django)
  migrations/     # las genera Django
```

## Reglas

- Otros módulos importan solo desde `public.py`. Los tipos puros de `domain/` (enumeraciones y clases de datos sin Django) también pueden importarse.
- Se permiten claves foráneas hacia modelos de otro módulo, para mantener la integridad de los datos. No se consultan ni se modifican sus tablas directamente: se pide por su servicio o selector.
- El endpoint (`views.py`) no tiene lógica de negocio: valida con el serializador y llama al servicio.
