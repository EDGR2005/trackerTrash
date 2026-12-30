import { useCallback, useEffect, useRef, useState } from "react";
import { ApiError, NetworkError } from "@/shared/api-client";
import { enqueue, queueSize, removeFirst, takeBatch } from "@/pwa/position-queue";
import { sendPositions } from "../api/operator";

export type GpsState = "idle" | "searching" | "ok" | "denied" | "unavailable";

export interface TrackerState {
  gps: GpsState;
  /** Precisión del último punto, en metros. */
  accuracy: number | null;
  lastSentAt: number | null;
  queued: number;
  online: boolean;
}

/** Un punto cada 4 s como máximo, para limitar el consumo de datos. */
const MIN_INTERVAL_MS = 4_000;
const FLUSH_EVERY_MS = 5_000;

/**
 * Sigue la ubicación mientras `tracking` es verdadero y la envía al servidor.
 * Cada punto entra primero a una cola local; se manda en lotes y solo se borra de la cola cuando el servidor
 * lo confirma, así no se pierde nada si se cae la señal.
 */
export function useTripTracker(tripId: number | null, tracking: boolean) {
  const [state, setState] = useState<TrackerState>({
    gps: "idle", accuracy: null, lastSentAt: null, queued: tripId ? queueSize(tripId) : 0, online: navigator.onLine,
  });
  const inFlight = useRef<Promise<void> | null>(null);

  const run = useCallback(async () => {
    if (tripId === null) return;
    for (let i = 0; i < 20; i++) {
      const batch = takeBatch(tripId);
      if (batch.length === 0) break;
      try {
        await sendPositions(tripId, batch);
        removeFirst(tripId, batch.length);
        setState((s) => ({ ...s, lastSentAt: Date.now(), online: true, queued: queueSize(tripId) }));
      } catch (error) {
        if (error instanceof NetworkError) {
          setState((s) => ({ ...s, online: false }));
          return; // sin señal: se conserva todo y se reintenta
        }
        if (error instanceof ApiError) {
          // Sesión vencida o servidor ocupado: se conservan los puntos para el siguiente intento.
          if (error.status === 401 || error.status === 429 || error.status >= 500) return;
          // 400, 403, 404, 409: el servidor nunca los aceptará; se descartan para no atascar la cola.
          removeFirst(tripId, batch.length);
          setState((s) => ({ ...s, queued: queueSize(tripId) }));
          continue;
        }
        throw error;
      }
    }
  }, [tripId]);

  /** Envía lo pendiente. Si ya hay un envío en curso, espera a ese en lugar de empezar otro. */
  const flushNow = useCallback((): Promise<void> => {
    if (!inFlight.current) {
      inFlight.current = run().finally(() => {
        inFlight.current = null;
      });
    }
    return inFlight.current;
  }, [run]);

  useEffect(() => {
    if (tripId === null || !tracking) return;
    if (!("geolocation" in navigator)) {
      setState((s) => ({ ...s, gps: "unavailable" }));
      return;
    }
    setState((s) => ({ ...s, gps: "searching", queued: queueSize(tripId) }));

    let last = 0;
    const watchId = navigator.geolocation.watchPosition(
      (position) => {
        if (position.timestamp - last < MIN_INTERVAL_MS) return;
        last = position.timestamp;
        enqueue(tripId, {
          lat: position.coords.latitude,
          lng: position.coords.longitude,
          recorded_at: new Date(position.timestamp).toISOString(),
          accuracy_m: position.coords.accuracy,
        });
        setState((s) => ({ ...s, gps: "ok", accuracy: position.coords.accuracy, queued: queueSize(tripId) }));
      },
      (error) => {
        const gps: GpsState =
          error.code === error.PERMISSION_DENIED ? "denied" : error.code === error.TIMEOUT ? "searching" : "unavailable";
        setState((s) => ({ ...s, gps }));
      },
      { enableHighAccuracy: true, maximumAge: 5_000, timeout: 30_000 },
    );

    const timer = window.setInterval(() => void flushNow(), FLUSH_EVERY_MS);
    const onOnline = () => {
      setState((s) => ({ ...s, online: true }));
      void flushNow();
    };
    const onOffline = () => setState((s) => ({ ...s, online: false }));
    window.addEventListener("online", onOnline);
    window.addEventListener("offline", onOffline);

    return () => {
      navigator.geolocation.clearWatch(watchId);
      window.clearInterval(timer);
      window.removeEventListener("online", onOnline);
      window.removeEventListener("offline", onOffline);
      setState((s) => ({ ...s, gps: "idle" }));
    };
  }, [tripId, tracking, flushNow]);

  return { ...state, flushNow };
}
