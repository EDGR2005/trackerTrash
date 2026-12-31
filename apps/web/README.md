# Interfaz web (PWA)

React, TypeScript y Vite. Una sola aplicación para tres audiencias:

| Audiencia | Rutas | Dispositivo principal |
|---|---|---|
| Ciudadanía | `/`, `/separar`, `/tips`, `/acopio` | Celular |
| Personal (los tres roles) | `/entrar`, `/contrasena` | Celular o computadora |
| Operador | `/operador` | Celular fijo en el camión |
| Gestión y administración | `/tablero` (el gestor, además, `/tablero/rutas`; el panel de Django vive en `/admin/`) | Computadora |

## Comandos

```bash
npm install
npm run dev        # http://localhost:5173 (reenvía /api y /admin a la API en el puerto 8000)
npm run typecheck  # revisa los tipos
npm run build      # revisa los tipos y genera dist/ con el service worker
npm run preview    # sirve dist/ para probar la versión de producción
npm run gen:api    # regenera los tipos desde el esquema OpenAPI de la API
```

Necesita la API en marcha (`apps/api`, puerto 8000) y la base de datos. Ver la documentación
(`docs/documentacion/index.html`, sección 12).

## Variables (`apps/web/.env`, ver `.env.example`)

| Variable | Qué hace |
|---|---|
| `VITE_MAP_CENTER` | Centro del mapa cuando aún no hay zona ni camión, como `lat,lng` |
| `VITE_API_TARGET` | A dónde reenvía el proxy de desarrollo (por defecto `http://127.0.0.1:8000`) |

## Dónde van las vistas

Cada funcionalidad tiene su carpeta y dentro, `views/` con sus pantallas. Una vista corresponde a una ruta.

```
src/
  app/                  router, marcos de página y proveedores
  features/<funcionalidad>/
    views/              pantallas
    components/         piezas que solo usa esta funcionalidad
    hooks/              consultas y lógica de la pantalla
    api/                llamadas HTTP de esta funcionalidad
  shared/               cliente de la API, sesión, mapa, etiquetas, componentes base
  pwa/                  cola de posiciones y pantalla encendida
  styles/               CSS
```

Las vistas no llaman a la API directamente: usan los hooks de su carpeta.

## Reglas

- Los tipos de la API vienen de `packages/contracts` (generados). No se escriben a mano.
- Nunca se inserta HTML con datos de la API: React escapa por defecto, y a Leaflet se le pasan nodos de texto.
- Los datos de la API nunca se guardan en caché del service worker.
- La ubicación, la pantalla encendida y el service worker solo funcionan con HTTPS (o `localhost`).
