# Vistas de administración

Audiencia: gestores y administradores, en computadora.

| Vista | Ruta | Mockup | Qué muestra |
|---|---|---|---|
| `ActiveTripsView` | `/tablero` | `admin_panel.html` | Indicadores, recorridos de hoy con avance y señal, y mapa de las unidades activas |

Cada vista es un componente por archivo. La vista arma la pantalla; los datos vienen de `../hooks/` y las piezas de `../components/`.

Las altas y ediciones de unidades, rutas, zonas, horarios, asignaciones y contenido (gestor) y de cuentas (administrador) se hacen en el panel de Django (`/admin/`), no aquí.

## Rutas y trazados

- `RoutesView` (`/tablero/rutas`): lista de rutas con su longitud y si tienen trazado.
- `RouteEditorView` (`/tablero/rutas/:routeId`): editor del trazado. Clic agrega un punto, arrastrar lo mueve, clic lo selecciona y un botón lo elimina. Importa y descarga GeoJSON. Solo administradores.

`ActiveTripsView` lo ven gestor y administrador (este último en solo lectura). `RoutesView` y `RouteEditorView` son solo del gestor: el guardia está en `app/router.tsx`.
