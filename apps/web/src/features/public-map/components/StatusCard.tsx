import type { ZoneStatus } from "@contracts";
import { clock, timeAgo } from "@/shared/format";
import { CITIZEN_STATUS, STEPS } from "@/shared/labels";
import { Badge, Card, Notice, Row } from "@/shared/ui";

function Eta({ status }: { status: ZoneStatus }) {
  if (status.status === "in_zone") return <p className="eta">Ahora</p>;
  if (status.eta_minutes === null) return null;
  return (
    <>
      <p className="eta">~ {status.eta_minutes} min</p>
      <p className="muted small">Llegada estimada (aproximada)</p>
    </>
  );
}

export function StatusCard({ status, now }: { status: ZoneStatus; now: number }) {
  const meta = CITIZEN_STATUS[status.status];
  const stepIndex = STEPS.findIndex((s) => s.key === status.status);
  const window = status.window_start && status.window_end ? `${status.window_start} – ${status.window_end}` : null;

  return (
    <Card className="status-card">
      <div className="status-head">
        <Badge tone={meta.tone}>{meta.label}</Badge>
        {status.unit && <span className="muted small">{status.unit.label}</span>}
      </div>

      <Eta status={status} />
      <p className="status-hint">{meta.hint}</p>

      {status.status === "no_signal" && (
        <Notice tone="warn">
          Sin señal desde {timeAgo(status.last_signal_at, now)}. La última posición que recibimos fue a las{" "}
          {clock(status.last_signal_at)}; no sabemos dónde está ahora.
        </Notice>
      )}

      {stepIndex >= 0 && (
        <ol className="steps" aria-label="Avance del camión hacia tu zona">
          {STEPS.map((step, index) => (
            <li key={step.key} className={index === stepIndex ? "step step-on" : "step"}
                aria-current={index === stepIndex ? "step" : undefined}>
              {step.label}
            </li>
          ))}
        </ol>
      )}

      {status.last_signal_at && <Row label="Última actualización">{timeAgo(status.last_signal_at, now)}</Row>}
      {window && <Row label="Horario de la ruta">{window}</Row>}
      <p className="muted small disclaimer">
        La hora es una estimación y puede cambiar por tráfico, desvíos o incidencias.
      </p>
    </Card>
  );
}
