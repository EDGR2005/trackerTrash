# trackerTrash

Plataforma web para seguir el camión de la basura en tiempo aproximado, con una guía para separar residuos y tips ambientales.

## Contenido

| Carpeta | Qué hay |
|---|---|
| `docs/` | Propuesta, presentaciones, mockups y la documentación (`docs/documentacion/index.html`) |
| `apps/api/` | Backend en Python (Django): monolito modular |
| `apps/web/` | Interfaz web (PWA en React): ciudadanía, operador y tablero |
| `packages/contracts/` | Tipos compartidos entre API y web |
| `database/` | Esquema limpio de la base de datos y su historial |
| `video/` | Video de funcionamiento (HyperFrames) |

## Para empezar

La referencia completa está en `docs/documentacion/index.html` (ábrelo en el navegador). Resumen:

```bash
docker compose up -d db                       # PostgreSQL de desarrollo (puerto 5433)
cd apps/api
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
cp -n ../../.env.example ../../.env           # -n: no pisa un .env que ya tengas
.venv/bin/python manage.py migrate
.venv/bin/python manage.py seed_demo          # datos de demostración
.venv/bin/python manage.py runserver
```

Panel en `/admin/`, documentación de la API en `/api/docs/` (solo en desarrollo).
Roles: administrador (cuentas), gestor (rutas, flota y contenido) y operador (su recorrido). `seed_demo` crea `admin`, `gestor1` y `operador1`. Las cuentas de administrador se crean con `manage.py create_admin <usuario>`.

Interfaz web, en otra terminal:

```bash
cd apps/web
npm install
npm run dev   # http://localhost:5173
```

Estado: el backend (API, reglas de negocio, base de datos, cuentas) y la interfaz web (PWA) están implementados y se verificaron a mano en un navegador de pruebas. Faltan las pruebas en teléfonos reales, las pruebas automatizadas y el despliegue. Ver la sección 2 de la documentación.
