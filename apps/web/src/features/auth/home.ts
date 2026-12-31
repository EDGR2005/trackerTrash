import type { Session } from "@contracts";

/** A dónde va una persona según su sesión. */
export function homeFor(session: Session | null): string {
  if (!session) return "/entrar";
  if (session.must_change_password) return "/contrasena";
  return session.role === "operator" ? "/operador" : "/tablero";
}
