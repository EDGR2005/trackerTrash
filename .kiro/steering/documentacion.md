---
inclusion: always
---

# Documentación del proyecto

La documentación profesional del proyecto es un único archivo HTML: `docs/documentacion/index.html`.
Se **genera**; no se edita a mano. Debe estar siempre al día con lo que incluye el proyecto.

## Regla

Cada vez que cambies algo del proyecto (código, modelos, API, reglas de negocio, configuración, entregables,
decisiones o estado), **actualiza la documentación en el mismo trabajo**, antes de dar la tarea por terminada.

## Cómo

1. Edita la fuente que corresponda:
   - Texto: `docs/documentacion/src/*.html` (una sección por archivo, numeradas).
   - Registro de cambios: añade una entrada arriba en `docs/documentacion/changelog.json` (versión, fecha, título, elementos).
     Sube la versión: parche para correcciones, menor para funcionalidad nueva.
   - Estado de componentes: tabla de `src/02-alcance-y-estado.html`. Marca como Hecho solo lo que está verificado.
   - Verificación: `src/14-verificacion.html`. Anota qué se comprobó y qué no. No afirmes lo que no probaste.
   - Decisiones: `src/15-decisiones.html` (tomadas y abiertas).
2. Regenera: `apps/api/.venv/bin/python docs/documentacion/build.py`.
   Las secciones de modelo de datos (7), API (8) y las cifras salen del código; no las escribas a mano.
3. Comprueba que el resultado es correcto: sin marcas `{{ }}` ni `<!--GEN` sin reemplazar, sin enlaces rotos.

## Si cambia la base de datos

1. `makemigrations`, revisa la migración y `migrate`.
2. `database/export_schema.sh` para regenerar `database/schema.sql` y `database/schema.sha256`.
3. Anota el cambio en `database/CHANGELOG.md` (fecha, motivo, migración).
4. `database/export_schema.sh --check` debe terminar en OK.
5. Regenera la documentación HTML.

## Estilo

Español, claro y directo. Describe lo que existe, no lo que se planea como si ya estuviera hecho.
Los datos de demostración se presentan como ilustrativos.
