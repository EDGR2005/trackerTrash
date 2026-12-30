import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { ApiError } from "@/shared/api-client";
import { TRIP_STATUS } from "@/shared/labels";
import { useWakeLock } from "@/pwa/useWakeLock";
import { Badge, Button, Card, Loading, Notice, Row } from "@/shared/ui";
import { useDocumentTitle } from "@/shared/useDocumentTitle";
import { useNow } from "@/shared/useNow";
import { finishTrip, pauseTrip, resumeTrip, startTrip } from "../api/operator";
import { GpsPanel } from "../components/GpsPanel";
import { IncidentForm } from "../components/IncidentForm";
import { useAssignment, useTripProgress } from "../hooks/useOperatorData";
import { useTripTracker } from "../hooks/useTripTracker";

export function TripControlView() {
  useDocumentTitle("Mi recorrido");
  const client = useQueryClient();
  const assignment = useAssignment();
  const now = useNow(2000);
  const [incidentOpen, setIncidentOpen] = useState(false);
  const [incidentSent, setIncidentSent] = useState(false);
  const [confirmFinish, setConfirmFinish] = useState(false);

  const trip = assignment.data?.trip ?? null;
  const open = trip?.status === "active" || trip?.status === "paused";
  const tracking = trip?.status === "active";
  const tracker = useTripTracker(trip?.id ?? null, tracking);
  const wake = useWakeLock(tracking);
  const progress = useTripProgress(trip?.id ?? null, open);

  const refresh = () => client.invalidateQueries({ queryKey: ["operator"] });
  const start = useMutation({ mutationFn: startTrip, onSuccess: refresh });
  // Antes de pausar o finalizar se envían los puntos pendientes: después el servidor ya no los aceptaría.
  const pause = useMutation({
    mutationFn: async (id: number) => {
      await tracker.flushNow();
      return pauseTrip(id);
    },
    onSuccess: refresh,
  });
  const resume = useMutation({ mutationFn: resumeTrip, onSuccess: refresh });
  const finish = useMutation({
    mutationFn: async (id: number) => {
      await tracker.flushNow();
      return finishTrip(id);
    },
    onSuccess: () => {
      setConfirmFinish(false);
      void refresh();
    },
  });
  const actionError = [start, pause, resume, finish].find((m) => m.isError)?.error;

  if (assignment.isPending) return <Loading />;
  if (assignment.isError) {
    const noRoute = assignment.error instanceof ApiError && assignment.error.status === 404;
    return (
      <div className="page page-narrow">
        <Notice tone={noRoute ? "warn" : "error"}>
          {noRoute ? "No tienes una ruta asignada para hoy. Avisa a tu administrador." : assignment.error.message}
        </Notice>
        {!noRoute && <Button variant="secondary" onClick={() => void assignment.refetch()}>Reintentar</Button>}
      </div>
    );
  }

  const a = assignment.data;
  const statusMeta = trip ? TRIP_STATUS[trip.status] : null;
  const pct = progress.data && progress.data.zones_total > 0
    ? Math.round((progress.data.zones_done / progress.data.zones_total) * 100)
    : 0;

  return (
    <div className="page page-narrow">
      <Card>
        <Row label="Ruta asignada">{a.route_name}</Row>
        <Row label="Unidad">{a.unit_label}</Row>
        {a.window_start && a.window_end && <Row label="Turno">{a.window_start} – {a.window_end}</Row>}
      </Card>

      <Card className="state-card">
        <div className="status-head">
          <Badge tone={statusMeta?.tone ?? "muted"}>{statusMeta?.label ?? "Sin iniciar"}</Badge>
        </div>
        {open && progress.data && (
          <>
            <p className="state-title">Avance: {progress.data.zones_done} de {progress.data.zones_total} zonas</p>
            <div className="bar" role="progressbar" aria-valuemin={0} aria-valuemax={100} aria-valuenow={pct}
                 aria-label="Avance del recorrido">
              <div className="bar-fill" style={{ width: `${pct}%` }} />
            </div>
            {progress.data.next_zone_name && <p className="muted small">Siguiente zona: {progress.data.next_zone_name}</p>}
          </>
        )}
        {!trip && <p className="muted">Cuando estés listo, inicia tu recorrido. La ubicación del camión se compartirá desde este teléfono.</p>}
        {trip?.status === "finished" && <p className="muted">Terminaste el recorrido de hoy. ¡Gracias!</p>}
      </Card>

      {open && <GpsPanel tracker={tracker} tracking={!!tracking} wake={wake} now={now} />}

      {actionError && <Notice tone="error">{actionError.message}</Notice>}
      {incidentSent && <Notice>Incidencia enviada.</Notice>}

      {incidentOpen && trip && (
        <IncidentForm tripId={trip.id} onDone={() => { setIncidentOpen(false); setIncidentSent(true); }} />
      )}

      <div className="actions">
        {(!trip || trip.status === "scheduled") && (
          <Button className="btn-big" loading={start.isPending} onClick={() => { setIncidentSent(false); start.mutate(); }}>
            Iniciar recorrido
          </Button>
        )}
        {trip?.status === "active" && (
          <Button className="btn-big" variant="secondary" loading={pause.isPending} onClick={() => pause.mutate(trip.id)}>
            Pausar recorrido
          </Button>
        )}
        {trip?.status === "paused" && (
          <Button className="btn-big" loading={resume.isPending} onClick={() => resume.mutate(trip.id)}>
            Reanudar recorrido
          </Button>
        )}
        {open && trip && !incidentOpen && (
          <Button className="btn-big" variant="secondary" onClick={() => { setIncidentSent(false); setIncidentOpen(true); }}>
            Reportar incidencia
          </Button>
        )}
        {open && trip && !confirmFinish && (
          <Button className="btn-big" variant="danger" onClick={() => setConfirmFinish(true)}>Finalizar recorrido</Button>
        )}
        {open && trip && confirmFinish && (
          <Card className="confirm">
            <p><strong>¿Finalizar el recorrido?</strong> Ya no podrás reanudarlo hoy.</p>
            <div className="button-row">
              <Button variant="danger" loading={finish.isPending} onClick={() => finish.mutate(trip.id)}>Sí, finalizar</Button>
              <Button variant="secondary" onClick={() => setConfirmFinish(false)}>Cancelar</Button>
            </div>
          </Card>
        )}
      </div>
    </div>
  );
}
