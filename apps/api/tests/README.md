# Pruebas

Cada módulo tiene su carpeta `tests/`. Esta carpeta es para pruebas que cruzan módulos.

- `domain/`: funciones puras (máquina de estados, estado del ciudadano, estimación). No necesitan base de datos.
- Servicios y endpoints: contra una base de datos de prueba, con `pytest-django`.
