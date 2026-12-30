import type { PositionIn } from "@contracts";

/**
 * Posiciones pendientes de enviar, por recorrido. Si el teléfono pierde la señal, se acumulan aquí
 * y se mandan en lote al volver. Se guardan en localStorage para sobrevivir a una recarga de la página.
 *
 * Límite: 5000 posiciones (unas 7 horas a una cada 5 s). Si se llena, se descartan las más viejas.
 */
const MAX = 5000;
const key = (tripId: number) => `tt:queue:${tripId}`;

export function loadQueue(tripId: number): PositionIn[] {
  try {
    const parsed: unknown = JSON.parse(localStorage.getItem(key(tripId)) ?? "[]");
    return Array.isArray(parsed) ? (parsed as PositionIn[]) : [];
  } catch {
    return [];
  }
}

function save(tripId: number, items: PositionIn[]): void {
  try {
    localStorage.setItem(key(tripId), JSON.stringify(items));
  } catch {
    /* almacenamiento lleno: se pierde esta escritura, no la aplicación */
  }
}

export function enqueue(tripId: number, position: PositionIn): void {
  const items = loadQueue(tripId);
  items.push(position);
  save(tripId, items.length > MAX ? items.slice(items.length - MAX) : items);
}

/** Las primeras `max` posiciones, sin sacarlas de la cola: se quitan solo cuando el servidor las confirma. */
export function takeBatch(tripId: number, max = 500): PositionIn[] {
  return loadQueue(tripId).slice(0, max);
}

export function removeFirst(tripId: number, count: number): void {
  save(tripId, loadQueue(tripId).slice(count));
}

export function queueSize(tripId: number): number {
  return loadQueue(tripId).length;
}

export function clearQueue(tripId: number): void {
  localStorage.removeItem(key(tripId));
}
