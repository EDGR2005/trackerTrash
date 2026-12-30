# Vistas de operador

Audiencia: operador, en el teléfono fijo del camión.

| Vista | Ruta | Mockup | Qué muestra |
|---|---|---|---|
| `TripControlView` | `/operador` | `operador_movil.html` | Ruta y turno, avance por zonas, estado del GPS, y controles para iniciar, pausar, reanudar, reportar incidencias y finalizar |

Cada vista es un componente por archivo. La vista arma la pantalla; los datos vienen de `../hooks/` y las piezas de `../components/`.

`hooks/useTripTracker.ts` sigue el GPS y envía las posiciones con una cola local (`src/pwa/position-queue.ts`) que solo se vacía cuando el servidor confirma. `src/pwa/useWakeLock.ts` mantiene la pantalla encendida.
