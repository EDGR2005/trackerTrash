# Vistas de acceso

Audiencia: personal del municipio (operador, gestor y administrador).

| Vista | Ruta | Mockup | Qué muestra |
|---|---|---|---|
| `LoginView` | `/entrar` | (sin mockup) | Inicio de sesión. Lleva a cada persona a su pantalla según su rol |
| `ChangePasswordView` | `/contrasena` | (sin mockup) | Cambio de contraseña. Obligatorio si la cuenta lo tiene pendiente: mientras tanto no se puede usar otra pantalla |

Cada vista es un componente por archivo. La vista arma la pantalla; los datos vienen de `../hooks/` y las piezas de `../components/`.

Los guardias de ruta (`RequireRole`, `RequireSession`) están en `components/guards.tsx`.
