import { useEffect, useState } from "react";

/** Hora actual que se refresca sola, para que "hace 20 s" avance sin volver a pedir datos. */
export function useNow(intervalMs = 5000): number {
  const [now, setNow] = useState(() => Date.now());
  useEffect(() => {
    const id = window.setInterval(() => setNow(Date.now()), intervalMs);
    return () => window.clearInterval(id);
  }, [intervalMs]);
  return now;
}
