# contracts

Tipos de lo que viaja entre la API y la interfaz web.

El backend es Python, así que la fuente de verdad es el **esquema OpenAPI** que genera la propia API
(`drf-spectacular`).

- `src/generated.ts`: tipos generados con `openapi-typescript`. **No se edita a mano.**
- `src/index.ts`: nombres cortos para esos tipos.

Para regenerar tras cambiar un endpoint, un serializador o un modelo expuesto por la API:

```bash
cd apps/web
npm run gen:api
```

Si un campo cambia en el backend, la interfaz falla al compilar y no en producción.
