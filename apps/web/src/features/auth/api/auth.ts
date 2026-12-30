import type { ChangePasswordRequest, LoginRequest, Session } from "@contracts";
import { api } from "@/shared/api-client";
import { clearSession, getSession } from "@/shared/session";

export const login = (body: LoginRequest) => api<Session>("/auth/login", { method: "POST", body, auth: false });

export const changePassword = (body: ChangePasswordRequest) =>
  api<Session>("/auth/change-password", { method: "POST", body });

/** Cierra la sesión en el servidor (revoca el token) y en este dispositivo. Si no hay red, se cierra igual en local. */
export async function logout(): Promise<void> {
  if (getSession()) {
    try {
      await api<void>("/auth/logout", { method: "POST" });
    } catch {
      /* sin red o sesión ya vencida: igual se cierra aquí */
    }
  }
  clearSession();
}
