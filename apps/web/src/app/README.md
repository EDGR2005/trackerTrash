# app/

Lo que une la aplicación; no contiene pantallas.

- `router.tsx`: asigna cada ruta a su vista. El operador y el tablero se cargan solo cuando hacen falta.
- `providers.tsx`: consultas (TanStack Query) y vigilancia del vencimiento de la sesión.
- `layouts/PublicLayout.tsx`: barra y pestañas Mapa / Separar / Tips.
- `layouts/StaffLayout.tsx`: marco de operador y de administración, con cambio de contraseña y salida.

Los guardias por rol están en `features/auth/components/guards.tsx`.
