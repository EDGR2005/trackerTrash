import type { ReactNode } from "react";
import { Navigate } from "react-router-dom";
import type { Session } from "@contracts";
import { useSession } from "@/shared/session";
import { homeFor } from "../home";

/** Exige una sesión de uno de los roles indicados. Con el cambio de contraseña pendiente, solo deja pasar a esa pantalla. */
export function RequireRole({ roles, children }: { roles: Array<Session["role"]>; children: ReactNode }) {
  const session = useSession();
  if (!session) return <Navigate to="/entrar" replace />;
  if (session.must_change_password) return <Navigate to="/contrasena" replace />;
  if (!roles.includes(session.role)) return <Navigate to={homeFor(session)} replace />;
  return <>{children}</>;
}

export function RequireSession({ children }: { children: ReactNode }) {
  const session = useSession();
  if (!session) return <Navigate to="/entrar" replace />;
  return <>{children}</>;
}
