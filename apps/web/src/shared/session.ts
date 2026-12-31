import { useSyncExternalStore } from "react";
import type { Session } from "@contracts";

/**
 * Sesión de la persona (operador, gestor o administrador). La ciudadanía no inicia sesión.
 *
 * El token vive en localStorage para que el teléfono del operador no pierda la sesión al recargar.
 * Compromiso conocido: el almacenamiento del navegador queda expuesto a un fallo XSS. Se mitiga con la vigencia
 * corta del token (12 h), sin scripts de terceros y con una política CSP en el servidor. Ver docs, sección 9.
 */
const KEY = "tt:session";
const listeners = new Set<() => void>();

function read(): Session | null {
  try {
    const raw = localStorage.getItem(KEY);
    return raw ? (JSON.parse(raw) as Session) : null;
  } catch {
    return null;
  }
}

let current: Session | null = read();

function emit(): void {
  listeners.forEach((l) => l());
}

export function getSession(): Session | null {
  return current;
}

export function setSession(session: Session): void {
  current = session;
  localStorage.setItem(KEY, JSON.stringify(session));
  emit();
}

export function updateSession(patch: Partial<Session>): void {
  if (!current) return;
  setSession({ ...current, ...patch });
}

export function clearSession(): void {
  if (current === null) return;
  current = null;
  localStorage.removeItem(KEY);
  emit();
}

/** Cierra la sesión local si su vigencia ya pasó. Se llama de forma periódica, nunca durante el render. */
export function checkExpiry(now: number = Date.now()): void {
  if (current && Date.parse(current.expires_at) <= now) clearSession();
}

function subscribe(listener: () => void): () => void {
  listeners.add(listener);
  return () => listeners.delete(listener);
}

// Otra pestaña inició o cerró sesión.
window.addEventListener("storage", (event) => {
  if (event.key === KEY) {
    current = read();
    emit();
  }
});

export function useSession(): Session | null {
  return useSyncExternalStore(subscribe, getSession, () => null);
}
