# Módulos de la API

Un monolito modular: un solo despliegue, límites claros por módulo. Cada módulo es una app de Django.
Consulta `docs/arquitectura.md` para el panorama completo.

| Carpeta | Módulo | Fase |
|---|---|---|
| `access/` | Acceso | MVP |
| `fleet/` | Flota | MVP |
| `trips/` | Recorridos | MVP |
| `tracking/` | Seguimiento | MVP |
| `content/` | Contenido ambiental | MVP |
| `notifications/` | Avisos | Fase 2 |
| `reports/` | Reportes | Fase 2 |

Los módulos Acceso, Flota, Recorridos, Seguimiento y Contenido están implementados. Avisos y Reportes son de la Fase 2 y todavía no tienen código.
