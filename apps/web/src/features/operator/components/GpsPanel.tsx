import { timeAgo } from "@/shared/format";
import { Notice } from "@/shared/ui";
import type { TrackerState } from "../hooks/useTripTracker";

const GPS_TEXT: Record<TrackerState["gps"], string> = {
  idle: "GPS en espera",
  searching: "Buscando señal GPS…",
  ok: "GPS activo",
  denied: "Sin permiso de ubicación",
  unavailable: "GPS no disponible",
};

export function GpsPanel({
  tracker,
  tracking,
  wake,
  now,
}: {
  tracker: TrackerState;
  tracking: boolean;
  wake: { supported: boolean; held: boolean };
  now: number;
}) {
  const good = tracking && tracker.gps === "ok";
  const sent = tracker.lastSentAt ? timeAgo(new Date(tracker.lastSentAt).toISOString(), now) : "aún sin enviar";

  return (
    <div className="gps">
      <div className="gps-line">
        <span className={`dot ${good ? "dot-ok" : "dot-off"}`} aria-hidden="true" />
        <span>
          {tracking ? GPS_TEXT[tracker.gps] : "GPS en pausa"}
          {good && tracker.accuracy !== null && ` · precisión ±${Math.round(tracker.accuracy)} m`}
        </span>
      </div>
      {tracking && (
        <p className="muted small">
          Último envío: {sent} · En cola: {tracker.queued} · {tracker.online ? "En línea" : "Sin conexión (se enviará al volver)"}
        </p>
      )}
      {tracking && tracker.gps === "denied" && (
        <Notice tone="error">
          No hay permiso para usar la ubicación. Actívalo en los ajustes del navegador para este sitio y vuelve a abrir esta
          página. Sin ubicación, el recorrido no aparece en el mapa.
        </Notice>
      )}
      {tracking && !wake.supported && (
        <Notice tone="warn">Este navegador no puede mantener la pantalla encendida. Desactiva el bloqueo automático de pantalla.</Notice>
      )}
      {tracking && wake.supported && !wake.held && (
        <Notice tone="warn">La pantalla podría apagarse y detener el envío. Mantén esta página abierta y a la vista.</Notice>
      )}
    </div>
  );
}
