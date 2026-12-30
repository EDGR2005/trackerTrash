# Vistas de mapa público

Audiencia: ciudadanía.

| Vista | Ruta | Mockup | Qué muestra |
|---|---|---|---|
| `MapView` | `/` | `publico_escritorio.html`, `publico_movil.html` | Búsqueda de colonia, estado del camión, estimación, última actualización y mapa. Recuerda la colonia en el dispositivo |

Cada vista es un componente por archivo. La vista arma la pantalla; los datos vienen de `../hooks/` y las piezas de `../components/`.

Si no hay señal del camión lo dice con la hora de la última posición y no presenta la posición vieja como actual.

Con señal débil: el modo ligero (`shared/lightMode.ts`) omite el mapa, los camiones y el trazado. El último estado recibido se guarda en `lastStatus.ts` y se muestra con `SavedStatus` como dato viejo cuando una consulta falla.
