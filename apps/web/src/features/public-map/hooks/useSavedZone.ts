import { useState } from "react";

export interface SavedZone {
  id: number;
  name: string;
}

const KEY = "tt:zone";

function load(): SavedZone | null {
  try {
    const parsed: unknown = JSON.parse(localStorage.getItem(KEY) ?? "null");
    if (parsed && typeof parsed === "object" && "id" in parsed && "name" in parsed) {
      const { id, name } = parsed as { id: unknown; name: unknown };
      if (typeof id === "number" && typeof name === "string") return { id, name };
    }
  } catch {
    /* dato dañado: se ignora */
  }
  return null;
}

/** La colonia elegida se recuerda en este dispositivo, para no buscarla cada vez. No se envía a ningún servidor. */
export function useSavedZone() {
  const [zone, setZone] = useState<SavedZone | null>(load);
  function save(next: SavedZone | null) {
    setZone(next);
    if (next) localStorage.setItem(KEY, JSON.stringify(next));
    else localStorage.removeItem(KEY);
  }
  return [zone, save] as const;
}
