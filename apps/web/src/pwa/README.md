# pwa/

- `position-queue.ts`: cola de posiciones pendientes por recorrido, en `localStorage`. Se vacía solo cuando el servidor confirma.
- `useWakeLock.ts`: mantiene la pantalla encendida durante un recorrido.

El manifiesto y el service worker los genera `vite-plugin-pwa` (ver `vite.config.ts`) al hacer `npm run build`.
