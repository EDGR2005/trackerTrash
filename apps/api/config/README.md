# config/

Proyecto de Django: `settings.py`, `urls.py`, `asgi.py` y `wsgi.py` (los genera `django-admin startproject config .`).

Toda la configuración sale de variables de entorno. Si falta una variable obligatoria, la aplicación no inicia.
Variables previstas: ver `.env.example` en la raíz.

Nunca se escriben valores secretos en el código ni en el repositorio.
