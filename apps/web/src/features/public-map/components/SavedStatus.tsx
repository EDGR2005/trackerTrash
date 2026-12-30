import { clock, timeAgo } from "@/shared/format";
import { CITIZEN_STATUS } from "@/shared/labels";
import { Badge, Card, Notice, Row } from "@/shared/ui";
import type { SavedStatus as Saved } from "../lastStatus";

/**
 * Último estado guardado en el dispositivo, para cuando no hay datos nuevos. Siempre se presenta como dato
 * viejo y sin la estimación: una hora calculada hace rato no sirve para decidir cuándo sacar la basura.
 */
export function SavedStatus({ saved, now, checking }: { saved: Saved; now: number; checking: boolean }) {
  const { status } = saved;
  const meta = CITIZEN_STATUS[status.status];
  const window = status.window_start && status.window_end ? `${status.window_start} – ${status.window_end}` : null;
  return (
    <Card className="status-card">
      <div className="status-head">
        <Badge tone="warn">{checking ? "Buscando datos nuevos" : "Sin conexión"}</Badge>
      </div>
      <Notice tone="warn">
        Lo último que recibimos fue a las {clock(new Date(saved.savedAt).toISOString())} ({timeAgo(new Date(saved.savedAt).toISOString(), now)}):{" "}
        {meta.label.toLowerCase()}. No sabemos dónde está el camión ahora.
      </Notice>
      {window && <Row label="Horario de la ruta">{window}</Row>}
      <p className="muted small disclaimer">Se actualizará solo cuando vuelva la señal.</p>
    </Card>
  );
}
