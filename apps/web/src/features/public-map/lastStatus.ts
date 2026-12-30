import type { ZoneStatus } from "@contracts";

const key = (zoneId: number) => `tt:last-status:${zoneId}`;

export interface SavedStatus {
  status: ZoneStatus;
  /** Cuándo llegó este dato a este dispositivo (ms desde 1970). */
  savedAt: number;
}

const sameDay = (a: number, b: number) => new Date(a).toDateString() === new Date(b).toDateString();

/** El último estado recibido de la zona, solo si es de hoy: el de otro día no dice nada del recorrido actual. */
export function loadLastStatus(zoneId: number): SavedStatus | null {
  try {
    const parsed = JSON.parse(localStorage.getItem(key(zoneId)) ?? "null") as SavedStatus | null;
    if (parsed && typeof parsed.savedAt === "number" && parsed.status && sameDay(parsed.savedAt, Date.now())) return parsed;
  } catch {
    /* dato dañado: se ignora */
  }
  return null;
}

export function saveLastStatus(zoneId: number, status: ZoneStatus): void {
  try {
    localStorage.setItem(key(zoneId), JSON.stringify({ status, savedAt: Date.now() } satisfies SavedStatus));
  } catch {
    /* sin espacio o sin almacenamiento: no es crítico */
  }
}
