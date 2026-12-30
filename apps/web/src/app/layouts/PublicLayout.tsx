import { NavLink, Outlet, Link } from "react-router-dom";

const TABS = [
  { to: "/", label: "Mapa", end: true },
  { to: "/separar", label: "Separar", end: false },
  { to: "/tips", label: "Tips", end: false },
];

export function PublicLayout() {
  return (
    <div className="shell">
      <header className="topbar">
        <Link to="/" className="brand">Camión Recolector</Link>
        <span className="topbar-note">Servicio de recolección municipal</span>
      </header>
      <nav className="tabs" aria-label="Secciones">
        {TABS.map((t) => (
          <NavLink key={t.to} to={t.to} end={t.end} className={({ isActive }) => (isActive ? "tab tab-on" : "tab")}>
            {t.label}
          </NavLink>
        ))}
      </nav>
      <div className="shell-body">
        <Outlet />
      </div>
      <footer className="public-footer">
        <Link to="/entrar">Personal del municipio</Link>
      </footer>
    </div>
  );
}
