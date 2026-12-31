import { Link, NavLink, Outlet } from "react-router-dom";
import { logout } from "@/features/auth/api/auth";
import { useSession } from "@/shared/session";

const TITLE = { operator: "Operador", manager: "Gestión", admin: "Administración" } as const;

export function StaffLayout() {
  const session = useSession();
  const role = session?.role;
  return (
    <div className="shell">
      <header className="topbar">
        <span className="brand">{role ? TITLE[role] : ""}</span>
        <span className="topbar-spacer" />
        <span className="topbar-note">{session?.display_name}</span>
      </header>
      <nav className="staff-nav" aria-label="Cuenta">
        {role !== "operator" && <NavLink to="/tablero" end>Tablero</NavLink>}
        {role === "manager" && (
          <>
            <NavLink to="/tablero/rutas">Rutas y trazados</NavLink>
            <a href="/admin/">Panel de Django (zonas, horarios, contenido)</a>
          </>
        )}
        {role === "admin" && <a href="/admin/">Cuentas (panel de Django)</a>}
        <Link to="/contrasena">Cambiar contraseña</Link>
        <button type="button" className="link-button" onClick={() => void logout()}>Salir</button>
      </nav>
      <div className="shell-body">
        <Outlet />
      </div>
    </div>
  );
}
