> **Documento reemplazado.** La documentación vigente del proyecto está en
> [`docs/documentacion/index.html`](documentacion/index.html), que se genera desde el código.
> Este archivo se conserva solo como referencia histórica y puede estar desactualizado
> (por ejemplo, menciona TypeScript en el backend, que hoy es Python con Django; habla de dos roles, que hoy son tres: administrador, gestor y operador; y propone pantallas y endpoints de administración que no se construyeron así).

# Arquitectura de la plataforma

Documento de diseño técnico. Complementa la propuesta (`docs/propuesta_seguimiento_camion_basura.pdf`) y usa los mockups de `docs/mockups/` como referencia de las pantallas.

**Estado:** borrador para revisión. Las decisiones abiertas están al final (sección 10).

## 1. Resumen

| Tema | Decisión |
|---|---|
| Estilo | Monolito modular: un solo despliegue, límites claros por módulo |
| Backend | Python con Django y Django REST Framework |
| Base de datos | PostgreSQL (con el ORM de Django) |
| Cliente | PWA en React, adaptable. Tres audiencias en una aplicación |
| Tiempo real | Consulta periódica cada 10 s en el piloto; SSE si hace falta después |
| Equipo en campo | Teléfono Android del municipio por camión, con soporte y cargador |

## 2. Por qué un monolito modular

- **La carga es pequeña.** Con 50 camiones enviando una posición cada 5 a 10 s son unas 5 a 10 escrituras por segundo. Un servidor con PostgreSQL lo maneja.
- **Los requisitos van a cambiar** tras el levantamiento y el piloto. Cambiar algo dentro de una aplicación es más barato que coordinar varios servicios.
- **El municipio tendrá que mantenerlo.** Menos piezas, menos fallas y menos costo de operación.
- **No se cierra ninguna puerta.** Cada módulo solo se comunica con los demás por su interfaz pública o por eventos. Si uno necesita crecer por separado, se extrae sin reescribirlo.

**Cuándo separar un módulo.** Solo con una razón medible. El candidato más probable es la recepción de posiciones, si el sistema crece a cientos de camiones.

## 3. Vista general

```mermaid
flowchart LR
  subgraph Campo
    OP["Teléfono Android del operador<br/>(página /operador)"]
  end
  subgraph Usuarios
    CIU["Ciudadanía<br/>(celular o computadora)"]
    ADM["Administración<br/>(computadora)"]
  end
  subgraph Plataforma
    WEB["Interfaz web (PWA)"]
    API["API (monolito modular)"]
    JOBS["Tareas en segundo plano"]
    DB[("PostgreSQL")]
  end
  OP -- "posiciones en lote (HTTPS)" --> API
  CIU --> WEB
  ADM --> WEB
  WEB -- "REST" --> API
  API --> DB
  JOBS --> DB
  API -. "web push (Fase 2)" .-> CIU
```

## 4. Estructura del repositorio

```
trackerTrash/
  apps/
    api/                      # backend (Django)
      config/                 # proyecto Django: settings, urls, wsgi/asgi
      modules/                # un módulo (app de Django) por responsabilidad (sección 5)
      shared/                 # errores y bus de eventos
      jobs/                   # documentación de las tareas en segundo plano
      tests/                  # pruebas que cruzan módulos
      pyproject.toml          # dependencias
    web/                      # interfaz (PWA)
      src/
        app/                  # router, layouts, protección de rutas
        features/             # una carpeta por funcionalidad (sección 6)
        shared/               # componentes y utilidades comunes
        pwa/                  # manifest, service worker, cola de posiciones
      public/
  packages/
    contracts/                # tipos de TypeScript generados desde el esquema OpenAPI de la API
  docs/                       # propuesta, mockups, este documento
```

Los nombres de carpetas y de código van en inglés (convención de la industria y de las librerías). Los textos que ve el usuario y la documentación van en español.

Las migraciones de la base de datos las genera Django dentro de la carpeta `migrations/` de cada módulo.

## 5. Backend

### 5.1 Módulos

| Carpeta | Módulo | Responsabilidad | Fase |
|---|---|---|---|
| `access` | Acceso | Usuarios operador y administrador, inicio de sesión, roles | MVP |
| `fleet` | Flota | Unidades, rutas, zonas, horarios, asignaciones | MVP |
| `trips` | Recorridos | Ciclo de vida del recorrido e incidencias | MVP |
| `tracking` | Seguimiento | Posiciones, última posición, estado y estimación | MVP |
| `content` | Contenido ambiental | Guía de separación, tips, puntos de acopio | MVP |
| `notifications` | Avisos | Notificaciones web push por colonia | Fase 2 |
| `reports` | Reportes | Historial, puntualidad, cobertura | Fase 2 |

Cada módulo es una app de Django y tiene su propio `README.md` con responsabilidades, dependencias y tablas.

### 5.2 Capas dentro de un módulo

```
<modulo>/
  models.py          # tablas (ORM de Django)
  services.py        # casos de uso que escriben o cambian estado
  selectors.py       # consultas de lectura
  serializers.py     # validación y forma de la entrada y la salida
  views.py           # endpoints HTTP
  urls.py
  public.py          # lo único que otros módulos pueden importar
  domain/            # reglas puras, sin Django ni base de datos
  migrations/
  management/commands/   # tareas en segundo plano
  tests/
```

> **Nota de vocabulario.** En Django, `views.py` contiene los **endpoints** de la API (lo que en otros marcos se llama controlador). Las **pantallas** que ve la persona son las vistas de React, en `apps/web` (sección 6). Son cosas distintas.

**Reglas**
1. Otros módulos importan solo desde `public.py`. Los tipos puros de `domain/` (enumeraciones y clases de datos sin Django) también pueden importarse.
2. Se permiten claves foráneas hacia modelos de otro módulo, para mantener la integridad de los datos. No se consultan ni se modifican sus tablas directamente: se pide por su servicio o selector.
3. El endpoint no tiene lógica de negocio: valida con el serializador y llama al servicio.
4. Las reglas importantes viven en `domain/` como funciones puras, para poder probarlas sin base de datos.
5. Las escrituras van en `services.py` y las lecturas en `selectors.py`. El ORM de Django ya cumple el papel de repositorio, por eso no se agrega otra capa encima.

### 5.3 Dependencias entre módulos

```mermaid
flowchart TD
  access
  fleet --> access
  trips --> fleet
  trips --> access
  tracking --> trips
  tracking --> fleet
  notifications -. "escucha eventos" .-> tracking
  reports -. "solo lectura" .-> trips
  reports -. "solo lectura" .-> tracking
  content
```

Las flechas continuas son llamadas directas por la interfaz pública. Las punteadas son eventos o lectura. No hay dependencias circulares.

### 5.4 Patrones usados

| Patrón | Dónde | Para qué |
|---|---|---|
| Máquina de estados | `trips/domain/trip_state.py` | El recorrido solo avanza por transiciones válidas |
| Estado derivado | `tracking/domain/citizen_status.py` | Función pura que calcula qué ve el vecino |
| Strategy | `tracking/domain/eta.py` | Cambiar el método de estimación sin tocar el resto |
| Observer (eventos internos) | `shared/events.py` | Desacoplar módulos |
| Servicios y selectores | `services.py` y `selectors.py` | Separar escrituras de lecturas. El ORM hace de repositorio |
| Adapter | Servicios externos (push, mapas) | Cambiar de proveedor sin tocar la lógica |

**No se usa:** event sourcing, CQRS completo ni DDD completo. Son demasiado para el tamaño del sistema. El historial de posiciones ya cubre lo necesario.

### 5.5 Estados del recorrido (operación)

```mermaid
stateDiagram-v2
  [*] --> scheduled
  scheduled --> active: iniciar
  scheduled --> cancelled: cancelar
  active --> paused: pausar
  paused --> active: reanudar
  active --> finished: finalizar
  paused --> finished: finalizar
  finished --> [*]
  cancelled --> [*]
```

### 5.6 Estado que ve el ciudadano

Se calcula para **la zona del ciudadano**, no para el recorrido en general. Las comprobaciones van en este orden y el orden importa:

1. Recorrido cancelado o programado, `not_started`.
2. Recorrido finalizado, `passed`.
3. La unidad ya pasó por una zona posterior, `passed`. Esto es verdad aunque ya no transmita.
4. Recorrido pausado, `paused`.
5. Sin señal desde hace más de `STALE_AFTER_SECONDS`, `no_signal`. Nunca se muestra una posición vieja como vigente.
6. La unidad está en la zona, `in_zone`.
7. Faltan `APPROACHING_WITHIN_ZONES` zonas o menos, `approaching`.
8. En cualquier otro caso, `on_the_way`.

| Código | Texto en pantalla |
|---|---|
| `not_started` | Aún no inicia el recorrido |
| `on_the_way` | En camino |
| `approaching` | Próximo |
| `in_zone` | Atendiendo tu zona |
| `passed` | Ya pasó |
| `paused` | Recorrido en pausa |
| `no_signal` | Sin señal (se muestra la hora de la última) |

### 5.7 Flujo de una posición

```mermaid
sequenceDiagram
  participant T as Teléfono del operador
  participant API as API (tracking)
  participant DB as PostgreSQL
  participant L as last_positions (tabla)
  participant E as Bus de eventos
  participant N as Avisos (Fase 2)
  T->>API: POST /trips/:id/positions (lote)
  API->>API: valida esquema, pertenencia al recorrido, rangos y fecha
  API->>DB: guarda las posiciones válidas
  API->>L: actualiza la última posición de la unidad
  API->>E: position.received
  API->>E: trip.zone_reached (si cambió de zona)
  E-->>N: decide si notificar a las suscripciones de esa zona
  API-->>T: 202 Accepted
```

**Última posición en una tabla.** El público consulta mucho más de lo que se escribe, así que la última posición de cada unidad vive en la tabla `last_positions`, con una fila por unidad que se actualiza en cada envío. Son decenas de filas, y la consulta es instantánea. Se eligió una tabla y no la memoria del proceso porque en producción la API corre en varios procesos (gunicorn), y cada uno tendría su propia copia y mostraría posiciones distintas. La tabla es la misma para todos. Las respuestas públicas llevan un caché HTTP de unos 5 a 10 segundos para no repetir la consulta por cada visita.

### 5.8 Estimación de llegada

- Interfaz `EtaStrategy` con un único método `estimate`.
- **MVP:** `RouteProgressEta`, con el avance en la ruta y los minutos promedio por zona.
- **Fase 2:** `HistoricalEta`, con recorridos anteriores.
- Siempre devuelve una estimación y el método usado, para poder medir su error en el piloto. Nunca se presenta como promesa de horario.

### 5.9 Validación de posiciones

Todo lo que llega por la API se valida en el borde. Una posición se descarta si:
- Latitud o longitud no son números o están fuera de rango.
- Es más vieja que `POSITION_MAX_AGE_SECONDS` o está más de 60 s en el futuro (reloj mal puesto).
- El recorrido no existe, no está activo o no pertenece al operador que la envía.

El teléfono puede mandar varias posiciones en un lote cuando estuvo sin señal.

### 5.10 API (borrador)

**Pública, sin sesión**

| Método y ruta | Uso |
|---|---|
| `GET /api/public/zones?query=` | Buscar colonia o calle |
| `GET /api/public/zones/:id/status` | Estado y estimación para una zona |
| `GET /api/public/units/active` | Unidades activas con su última posición |
| `GET /api/public/content/guide` | Guía de separación |
| `GET /api/public/content/tips` | Tips y tip del día |
| `GET /api/public/content/drop-off-points` | Puntos de acopio |
| `POST /api/public/push/subscriptions` | Activar avisos para una zona (Fase 2) |
| `DELETE /api/public/push/subscriptions/:id` | Desactivarlos (Fase 2) |

**Operador, con sesión**

| Método y ruta | Uso |
|---|---|
| `POST /api/auth/login` | Iniciar sesión |
| `GET /api/operator/assignment` | Ruta y turno asignados |
| `POST /api/trips/:id/start`, `pause`, `resume`, `finish` | Cambiar el estado del recorrido |
| `POST /api/trips/:id/positions` | Enviar posiciones en lote |
| `POST /api/trips/:id/incidents` | Reportar una incidencia |

**Administración, con sesión y rol de administrador**

| Método y ruta | Uso |
|---|---|
| `GET /api/admin/trips/active` | Recorridos del día con estado de la señal |
| CRUD `/api/admin/units`, `routes`, `zones`, `schedules`, `users` | Gestión de flota y usuarios |
| CRUD `/api/admin/content/*` | Editar la guía, los tips y los puntos de acopio |

La API pública solo expone lo necesario: posición de la unidad, ruta y estado. **Nunca** datos del operador.

### 5.11 Modelo de datos (resumen)

| Tabla | Contenido clave |
|---|---|
| `users` | Operadores y administradores, rol, contraseña con hash |
| `units` | Etiqueta pública (por ejemplo, "Unidad 03"), activa o no |
| `routes` | Nombre de la ruta |
| `zones` | Colonia o zona, polígono o punto de referencia |
| `route_zones` | Orden de cada zona dentro de la ruta y minutos promedio |
| `schedules` | Días y ventana horaria por ruta |
| `assignments` | Unidad y operador asignados a una ruta por fecha |
| `trips` | Estado, hora de inicio y fin, ruta, unidad |
| `positions` | Recorrido, latitud, longitud, `recorded_at`, `received_at` |
| `last_positions` | Una fila por unidad con su última posición válida |
| `incidents` | Recorrido, tipo, nota, hora |
| `push_subscriptions` | Suscripción anónima y zona (Fase 2) |
| `pending_notifications` | Avisos por enviar; una tarea los envía (Fase 2) |
| `content_categories`, `content_tips`, `drop_off_points` | Contenido ambiental editable |

Se guarda `recorded_at` (cuando el teléfono tomó la posición) y `received_at` (cuando llegó). La diferencia mide la conectividad en el piloto.

## 6. Frontend

### 6.1 Dónde van las vistas

Las pantallas (vistas) viven dentro de su funcionalidad, en `views/`. Una vista corresponde a una ruta.

```
apps/web/src/features/<funcionalidad>/
  views/        # pantallas
  components/   # piezas que solo usa esta funcionalidad
  hooks/        # lógica de la pantalla y consultas
  api/          # llamadas HTTP de esta funcionalidad
```

Las vistas no llaman a la API directamente: usan los hooks de su carpeta. El router, los marcos de página y la protección de rutas están en `app/`. No hay pantallas ahí.

### 6.2 Mapa de vistas y mockups

| Funcionalidad | Vista | Ruta | Mockup |
|---|---|---|---|
| `public-map` | `MapView` | `/` | `publico_escritorio.html`, `publico_movil.html` |
| `eco-guide` | `SeparationGuideView` | `/separar` | `eco_separacion_movil.html`, `eco_escritorio.html` |
| `eco-guide` | `TipsView` | `/tips` | `eco_tips_movil.html` |
| `eco-guide` | `DropOffPointsView` | `/acopio` | Sin mockup |
| `operator` | `LoginView` | `/operador/entrar` | Sin mockup |
| `operator` | `TripControlView` | `/operador` | `operador_movil.html` |
| `admin` | `ActiveTripsView` | `/admin` | `admin_panel.html` |
| `admin` | `FleetView` | `/admin/unidades` | Sin mockup |
| `admin` | `RoutesView` | `/admin/rutas` | Sin mockup |
| `admin` | `ContentView` | `/admin/contenido` | Sin mockup |
| `admin` | `UsersView` | `/admin/usuarios` | Sin mockup |
| `notifications` | `SubscribeView` | `/avisos` | Sin mockup (Fase 2) |

Cada carpeta `views/` tiene un `README.md` con el detalle de sus vistas.

### 6.3 Marcos de página (`app/layouts/`)

- **Público:** barra superior y pestañas Mapa, Separar y Tips (como en los mockups).
- **Operador:** pantalla simple de celular con botones grandes.
- **Administración:** menú lateral y área de contenido.

### 6.4 Piezas del operador

El teléfono del operador necesita tres cosas que el navegador no hace solo:
- `pwa/wake-lock.ts`: mantiene la pantalla encendida durante el recorrido.
- `pwa/position-queue.ts`: guarda posiciones cuando no hay señal y las envía en lote al volver.
- Si se pierden posiciones con la pantalla bloqueada, el respaldo es una app de rastreo en segundo plano (Traccar Client) que envía al mismo endpoint.

### 6.5 Datos y estado

- Una librería de consultas (TanStack Query) para refrescar la posición cada 10 s y manejar carga y errores.
- Los tipos de las respuestas se generan desde el esquema OpenAPI de la API (`packages/contracts`). Mientras la API no exista, hay una versión escrita a mano.
- Los textos en español de cada estado están en `shared/status-labels.ts`.

## 7. Seguridad y privacidad

- HTTPS en todo. Contraseñas con hash. Roles de acceso. Registro de la actividad administrativa.
- Sesión con vencimiento. El token del operador solo permite enviar posiciones a su propio recorrido.
- Límite de peticiones en la API pública y en el inicio de sesión.
- Validación de entrada en todos los bordes (sección 5.9).
- Los secretos van en variables de entorno, nunca en el código. Ver `.env.example`.
- La ubicación se asocia a la unidad y al recorrido. La interfaz pública no muestra datos del operador.
- El teléfono es del municipio y solo transmite mientras el recorrido está activo.
- El municipio define cuánto tiempo se conserva el historial. Una tarea en segundo plano borra lo que exceda esa política.

## 8. Despliegue

- **Piloto:** un servidor (o un servicio gestionado) con la API en gunicorn, PostgreSQL y las tareas en segundo plano programadas con `cron` o `systemd`. La interfaz web se sirve como archivos estáticos.
- **Respaldos:** copia diaria de la base de datos.
- **Observabilidad mínima:** registros de la API y alerta si ninguna unidad activa reporta durante unos minutos.

## 9. Pruebas

- **Unitarias** de las funciones puras de `domain/`: máquina de estados, estado del ciudadano, estimación, validación de posiciones. No necesitan base de datos.
- **De servicios y endpoints**, contra una base de datos de prueba, con `pytest-django`.
- **En campo**, durante el piloto, con las métricas de la propuesta: porcentaje de recorridos que transmiten, error entre la hora estimada y la real, y tiempo sin señal.

## 10. Decisiones abiertas

| Decisión | Opciones | Qué la define |
|---|---|---|
| Panel administrativo | El admin que trae Django para altas y ediciones, o vistas propias en React | Ahorra mucho trabajo en el piloto. Ver nota abajo |
| Tiempo real | Consulta cada 10 s o SSE | Resultado del piloto. SSE exigiría ASGI |
| Mapa de fondo | OpenStreetMap o proveedor de pago | Volumen de visitas y condiciones de uso |
| Recolección diferenciada por día | Sí o no | Si el municipio recolecta por tipo de residuo. Define si se muestra "hoy se recolecta orgánica" |
| Política de conservación del historial | Plazo en meses | El municipio |

**Decidido:** monolito modular, Python con Django, PostgreSQL, PWA en React y teléfonos Android del municipio.

**Nota sobre el panel administrativo.** Django incluye un panel de administración listo para crear y editar unidades, rutas, zonas, usuarios y contenido. Para el piloto puede cubrir `FleetView`, `RoutesView`, `ContentView` y `UsersView` casi sin escribir código. Solo `ActiveTripsView` (el tablero con el mapa) necesitaría ser una pantalla propia. Se pueden construir las vistas propias después, si el municipio las pide.

## 11. Qué ya existe en el código

El repositorio tiene la estructura, los README de cada módulo y vista, y estas piezas con código, comprobadas:

- `modules/trips/domain/trip_state.py`: máquina de estados del recorrido.
- `modules/tracking/domain/citizen_status.py`: estado que ve el ciudadano.
- `modules/tracking/domain/eta.py`: contrato de estimación y la versión del MVP.
- `modules/tracking/domain/position_validation.py`: validación de posiciones.
- `shared/events.py`: bus de eventos interno.
- `shared/errors.py`: errores de aplicación.
- `pyproject.toml`: dependencias.

Todo lo demás (proyecto Django, modelos, servicios, endpoints, vistas de la interfaz y migraciones) está pendiente.
