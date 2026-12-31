import { useMemo } from "react";
import { timeAgo } from "@/shared/format";
import { TRIP_STATUS } from "@/shared/labels";
import { LazyMap } from "@/shared/map/LazyMap";
import type { MapMarker } from "@/shared/map/LeafletMap";
import { useActiveUnits } from "@/shared/queries/units";
import { useSession } from "@/shared/session";
import { Badge, Card } from "@/shared/ui";
import { QueryState } from "@/shared/ui/QueryState";
import { useDocumentTitle } from "@/shared/useDocumentTitle";
import { useNow } from "@/shared/useNow";
import { useAdminTrips } from "../hooks/useAdminTrips";

function Kpi({ value, label, warn = false }: { value: number; label: string; warn?: boolean }) {
  return (
    <Card className="kpi">
      <strong className={warn ? "kpi-value kpi-warn" : "kpi-value"}>{value}</strong>
      <span className="muted small">{label}</span>
    </Card>
  );
}

export function ActiveTripsView() {
  useDocumentTitle("Tablero");
  const session = useSession();
  const trips = useAdminTrips();
  const units = useActiveUnits();
  const now = useNow();

  const markers = useMemo<MapMarker[]>(
    () =>
      (units.data ?? []).flatMap((u) =>
        u.lat === null || u.lng === null
          ? []
          : [{
              id: `unit-${u.unit_id}`, lat: u.lat, lng: u.lng,
              kind: u.signal === "stale" ? ("unit-stale" as const) : ("unit-live" as const),
              label: `${u.label} · ${u.route_name}${u.signal === "stale" ? " (sin señal)" : ""}`,
            }],
      ),
    [units.data],
  );

  return (
    <div className="page page-wide">
      <h1>Recorridos de hoy</h1>
      <QueryState query={trips}>
        {({ summary, trips: rows }) => (
          <>
            <div className="kpis">
              <Kpi value={summary.active_trips} label="Recorridos activos" />
              <Kpi value={summary.transmitting} label="Transmitiendo" />
              <Kpi value={summary.no_signal} label="Sin señal" warn={summary.no_signal > 0} />
              <Kpi value={summary.incidents_today} label="Incidencias de hoy" />
            </div>

            <div className="dashboard">
              <Card className="table-card">
                {rows.length === 0 ? (
                  <p className="muted">Hoy no hay asignaciones.{" "}
                    {session?.role === "manager" ? "Créalas en el panel de Django." : "Las crea un gestor."}</p>
                ) : (
                  <div className="table-wrap">
                    <table>
                      <thead>
                        <tr>
                          <th>Unidad</th><th>Ruta</th><th>Operador</th><th>Avance</th><th>Última señal</th><th>Estado</th>
                        </tr>
                      </thead>
                      <tbody>
                        {rows.map((r) => {
                          const meta = TRIP_STATUS[r.status];
                          const open = r.status === "active" || r.status === "paused";
                          return (
                            <tr key={`${r.unit_label}-${r.route_name}`}>
                              <td>{r.unit_label}</td>
                              <td>{r.route_name}</td>
                              <td>{r.operator_name}</td>
                              <td>{r.progress_done}/{r.progress_total}</td>
                              <td>{r.last_signal_at ? timeAgo(r.last_signal_at, now) : "—"}</td>
                              <td>
                                <Badge tone={meta.tone}>{meta.label}</Badge>{" "}
                                {open && r.signal === "stale" && <Badge tone="warn">Sin señal</Badge>}
                              </td>
                            </tr>
                          );
                        })}
                      </tbody>
                    </table>
                  </div>
                )}
              </Card>
              <div className="map-area map-area-admin">
                <LazyMap markers={markers} fitKey={`units:${markers.length}`} label="Mapa de las unidades activas" />
              </div>
            </div>
          </>
        )}
      </QueryState>
    </div>
  );
}
