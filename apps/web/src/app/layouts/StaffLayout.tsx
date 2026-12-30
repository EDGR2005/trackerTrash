import { Link, NavLink, Outlet } from "react-router-dom";
import { logout } from "@/features/auth/api/auth";
import { useSession } from "@/shared/session";

export function StaffLayout({ title, showAdminLink = false }: { title: string; showAdminLink?: boolean }) {
  const session = useSession();
  return (
    <div className="shell">
      <header className="topbar">
        <span className="brand">{title}</span>
        <span className="topbar-spacer" />
        <span className="topbar-note">{session?.display_name}</span>
      </header>
      <nav className="staff-nav" aria-label="Cuenta">
        {showAdminLink && (
          <>
            <NavLink to="/tablero" end>Tablero</NavLink>
            <NavLink to="/tablero/rutas">Rutas y trazados</NavLink>
            <a href="/admin/">Panel de administración</a>
          </>
        )}
        <Link to="/contrasena">Cambiar contraseña</Link>
        <button type="button" className="link-button" onClick={() => void logout()}>Salir</button>
      </nav>
      <div className="shell-body">
        <Outlet />
      </div>
    </div>
  );
}

export const OperatorLayout = () => <StaffLayout title="Operador" />;
export const AdminLayout = () => <StaffLayout title="Tablero" showAdminLink />;
