# Módulo Flota

Unidades, rutas, zonas, horarios y asignaciones.

## Responsabilidades

- Altas y edición de unidades, rutas y zonas
- Orden de las zonas dentro de cada ruta
- Horarios por colonia
- Asignar unidad y operador a una ruta

## Depende de

Acceso.

## Tablas propias

`units`, `routes`, `zones`, `route_zones`, `schedules`, `assignments`

## Archivos

```
fleet/
  apps.py         # configuración de la app Django
  models.py       # tablas (ORM de Django)
  admin.py        # panel de administración de Django
  selectors.py    # consultas de lectura
  serializers.py  # validación y forma de la entrada y la salida
  views.py        # endpoints HTTP (en Django, "views" son controladores, no pantallas)
  urls.py         # rutas del módulo
  public.py       # lo único que otros módulos pueden importar
  migrations/     # las genera Django
```

## Reglas

- Otros módulos importan solo desde `public.py`. Los tipos puros de `domain/` (enumeraciones y clases de datos sin Django) también pueden importarse.
- Se permiten claves foráneas hacia modelos de otro módulo, para mantener la integridad de los datos. No se consultan ni se modifican sus tablas directamente: se pide por su servicio o selector.
- El endpoint (`views.py`) no tiene lógica de negocio: valida con el serializador y llama al servicio.

## Trazado de la ruta

`routes.path` guarda el trazado como GeoJSON `LineString` (`[lng, lat]`), opcional. La validación está en `domain/route_path.py` (2 a 3000 puntos, 6 decimales, sin puntos repetidos seguidos); `services.set_route_path` lo guarda.

- `GET /api/public/routes/{id}/path`: público, con caché de 5 minutos.
- `GET /api/admin/routes`, `GET /api/admin/routes/{id}`, `PUT /api/admin/routes/{id}/path`: solo administradores. El cuerpo es `{"path": ...}`; `null` borra el trazado.

El cálculo automático del trazado no está incluido: sería un módulo opcional aparte (`routing`), descrito en la documentación.
