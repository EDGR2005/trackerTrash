"""
Configuración de Django.

Todo lo que cambia entre ambientes sale de variables de entorno (ver `.env.example`).
Si falta una variable obligatoria, la aplicación no inicia.
"""
from __future__ import annotations

import os
from pathlib import Path

import dj_database_url
from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = BASE_DIR.parent.parent

# Entorno
_ENV_PREFIXES = (
    "DJANGO_", "DATABASE_", "STALE_", "APPROACHING_", "POSITION_", "TOKEN_", "TIME_ZONE", "VAPID_", "TT_",
)


def _load_dotenv(path: Path) -> None:
    """Carga `.env` sin pisar variables ya definidas. Solo toma las variables del proyecto."""
    if not path.is_file():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        if key.startswith(_ENV_PREFIXES):
            os.environ.setdefault(key, value.strip().strip('"').strip("'"))


_load_dotenv(REPO_ROOT / ".env")


def env_bool(name: str, default: bool = False) -> bool:
    return os.environ.get(name, str(default)).strip().lower() in {"1", "true", "yes", "si", "sí"}


def env_int(name: str, default: int) -> int:
    try:
        return int(os.environ.get(name, default))
    except ValueError as exc:
        raise ImproperlyConfigured(f"{name} debe ser un número entero") from exc


DEBUG = env_bool("DJANGO_DEBUG", False)

_PLACEHOLDER_KEYS = {"cambia-esto", "changeme", "secret"}
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "")
if not SECRET_KEY:
    if not DEBUG:
        raise ImproperlyConfigured("DJANGO_SECRET_KEY es obligatoria cuando DJANGO_DEBUG es falso")
    SECRET_KEY = "dev-only-insecure-key-do-not-use-in-production-0123456789"
elif not DEBUG and (SECRET_KEY in _PLACEHOLDER_KEYS or len(SECRET_KEY) < 32):
    raise ImproperlyConfigured("DJANGO_SECRET_KEY debe tener al menos 32 caracteres y no ser un valor de ejemplo")

ALLOWED_HOSTS = [h.strip() for h in os.environ.get("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1").split(",") if h.strip()]

# Orígenes desde los que se aceptan formularios. En desarrollo, el servidor de Vite (puerto 5173) reenvía /admin/
# a la API, y el navegador manda ese origen; sin esto Django rechaza el inicio de sesión del panel con un 403.
CSRF_TRUSTED_ORIGINS = [o.strip() for o in os.environ.get("DJANGO_CSRF_TRUSTED_ORIGINS", "").split(",") if o.strip()]
if DEBUG:
    CSRF_TRUSTED_ORIGINS += ["http://localhost:5173", "http://127.0.0.1:5173"]
# Aplicaciones
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "drf_spectacular",
    "modules.access",
    "modules.fleet",
    "modules.trips",
    "modules.tracking",
    "modules.content",
]
if DEBUG:
    INSTALLED_APPS.append("dev_tools")

AUTH_USER_MODEL = "access.User"
# Cuenta el número de intentos fallidos y bloquea la cuenta; también protege el panel /admin/.
AUTHENTICATION_BACKENDS = ["modules.access.backends.LockoutBackend"]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

# Base de datos
_db_url = os.environ.get("DATABASE_URL", "")
if not _db_url:
    if not DEBUG:
        raise ImproperlyConfigured("DATABASE_URL es obligatoria cuando DJANGO_DEBUG es falso")
    _db_url = f"sqlite:///{BASE_DIR / 'db.sqlite3'}"
DATABASES = {"default": dj_database_url.parse(_db_url, conn_max_age=60)}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 10}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# Idioma y hora
LANGUAGE_CODE = "es-mx"
TIME_ZONE = os.environ.get("TIME_ZONE", "America/Mexico_City")
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

# API
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ["modules.access.authentication.ExpiringTokenAuthentication"],
    # Seguro por defecto: toda vista exige sesión salvo que declare AllowAny.
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "EXCEPTION_HANDLER": "shared.http.exception_handler",
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.UserRateThrottle",
        "rest_framework.throttling.ScopedRateThrottle",
    ],
    "DEFAULT_THROTTLE_RATES": {
        "anon": os.environ.get("THROTTLE_ANON", "120/min"),
        "user": os.environ.get("THROTTLE_USER", "600/min"),
        "login": os.environ.get("THROTTLE_LOGIN", "30/min"),
    },
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"]
    + (["rest_framework.renderers.BrowsableAPIRenderer"] if DEBUG else []),
}

SPECTACULAR_SETTINGS = {
    "TITLE": "API de seguimiento del camión de basura",
    "DESCRIPTION": "Consulta pública del servicio, control de recorridos por el operador, tablero de recorridos y gestión de rutas para gestores y administradores.",
    "VERSION": "0.1.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "COMPONENT_SPLIT_REQUEST": True,
}

# Parámetros del negocio
TOKEN_TTL_HOURS = env_int("TOKEN_TTL_HOURS", 12)
#: Intentos fallidos seguidos que bloquean una cuenta, y por cuántos minutos.
LOGIN_MAX_FAILURES = env_int("LOGIN_MAX_FAILURES", 5)
LOGIN_LOCKOUT_MINUTES = env_int("LOGIN_LOCKOUT_MINUTES", 15)
#: Segundos sin señal a partir de los cuales una posición deja de mostrarse como vigente.
STALE_AFTER_SECONDS = env_int("STALE_AFTER_SECONDS", 90)
#: Cuántas zonas antes de la del ciudadano se considera "próximo".
APPROACHING_WITHIN_ZONES = env_int("APPROACHING_WITHIN_ZONES", 2)
#: Posiciones más viejas que esto se descartan.
POSITION_MAX_AGE_SECONDS = env_int("POSITION_MAX_AGE_SECONDS", 86400)
#: Tolerancia para relojes adelantados.
POSITION_MAX_FUTURE_SECONDS = env_int("POSITION_MAX_FUTURE_SECONDS", 60)

# Seguridad en producción
if not DEBUG:
    SECURE_SSL_REDIRECT = env_bool("DJANGO_SSL_REDIRECT", True)
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = env_int("DJANGO_HSTS_SECONDS", 31536000)
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    if env_bool("DJANGO_BEHIND_PROXY", False):
        SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {"plain": {"format": "%(asctime)s %(levelname)s %(name)s: %(message)s"}},
    "handlers": {"console": {"class": "logging.StreamHandler", "formatter": "plain"}},
    "root": {"handlers": ["console"], "level": "INFO"},
}
