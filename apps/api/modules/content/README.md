# Módulo Contenido ambiental

Guía de separación, tips, tip del día y puntos de acopio.

## Responsabilidades

- Categorías, tips y puntos de acopio editables
- Entregar el contenido al público
- Elegir el tip del día

## Depende de

Ninguna.

## Tablas propias

`content_categories`, `content_tips`, `drop_off_points`

## Archivos

```
content/
  apps.py         # configuración de la app Django
  models.py       # tablas (ORM de Django)
  admin.py        # panel de administración de Django
  selectors.py    # consultas de lectura
  serializers.py  # validación y forma de la entrada y la salida
  views.py        # endpoints HTTP (en Django, "views" son controladores, no pantallas)
  urls.py         # rutas del módulo
  migrations/     # las genera Django
```

## Reglas

- Otros módulos importan solo desde `public.py`. Los tipos puros de `domain/` (enumeraciones y clases de datos sin Django) también pueden importarse.
- Se permiten claves foráneas hacia modelos de otro módulo, para mantener la integridad de los datos. No se consultan ni se modifican sus tablas directamente: se pide por su servicio o selector.
- El endpoint (`views.py`) no tiene lógica de negocio: valida con el serializador y llama al servicio.
