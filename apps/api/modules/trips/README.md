# Módulo Recorridos

Ciclo de vida de un recorrido y sus incidencias.

## Responsabilidades

- Iniciar, pausar, reanudar y finalizar
- Validar transiciones (máquina de estados)
- Registrar incidencias
- Publicar `TripStarted` y `TripFinished`

## Depende de

Flota, Acceso.

## Tablas propias

`trips`, `incidents`

## Archivos

```
trips/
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
  migrations/     # las genera Django
```

## Reglas

- Otros módulos importan solo desde `public.py`. Los tipos puros de `domain/` (enumeraciones y clases de datos sin Django) también pueden importarse.
- Se permiten claves foráneas hacia modelos de otro módulo, para mantener la integridad de los datos. No se consultan ni se modifican sus tablas directamente: se pide por su servicio o selector.
- El endpoint (`views.py`) no tiene lógica de negocio: valida con el serializador y llama al servicio.
