# shared/

Código que usan varias funcionalidades.

- `api-client.ts`: la única forma de llamar a la API. Añade el token, convierte los errores y cierra la sesión local ante un `401`.
- `session.ts`: la sesión del personal en `localStorage`, con vencimiento y sincronía entre pestañas.
- `labels.ts`: textos en español de los estados de la API.
- `format.ts`, `useNow.ts`, `useDocumentTitle.ts`: tiempo relativo ("hace 20 s") y título de la página.
- `map/`: mapa con Leaflet (`LeafletMap`), su versión de carga diferida (`LazyMap`) y la configuración.
- `queries/units.ts`: unidades activas, usadas por el mapa público y el tablero.
- `ui/`: botón, insignia, tarjeta, avisos y estado de carga y error.
