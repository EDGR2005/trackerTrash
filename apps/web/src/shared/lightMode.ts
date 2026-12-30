import { useState } from "react";

const KEY = "tt:light";

interface NetworkInformation {
  saveData?: boolean;
  effectiveType?: string;
}

/** Chrome en Android informa del ahorro de datos y del tipo de red; otros navegadores no, y entonces no se activa solo. */
function slowConnection(): boolean {
  const info = (navigator as Navigator & { connection?: NetworkInformation }).connection;
  return Boolean(info?.saveData) || info?.effectiveType === "slow-2g" || info?.effectiveType === "2g";
}

function initial(): boolean {
  try {
    const saved = localStorage.getItem(KEY);
    if (saved === "1") return true;
    if (saved === "0") return false;
  } catch {
    /* sin almacenamiento: se decide por la red */
  }
  return slowConnection();
}

/** Modo ligero: sin mapa y sin consultar camiones ni trazado. Lo que elige la persona gana sobre la detección automática. */
export function useLightMode() {
  const [light, setLight] = useState(initial);
  function change(next: boolean) {
    setLight(next);
    try {
      localStorage.setItem(KEY, next ? "1" : "0");
    } catch {
      /* se aplica en esta sesión aunque no se pueda recordar */
    }
  }
  return [light, change] as const;
}
