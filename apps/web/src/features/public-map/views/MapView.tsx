import { useMemo } from "react";
import { useState } from "react";
import { ApiError } from "@/shared/api-client";
import { LazyMap } from "@/shared/map/LazyMap";
import type { MapMarker } from "@/shared/map/LeafletMap";
import { useActiveUnits } from "@/shared/queries/units";
import { Loading, Notice } from "@/shared/ui";
import { useDocumentTitle } from "@/shared/useDocumentTitle";
import { useNow } from "@/shared/useNow";
import { StatusCard } from "../components/StatusCard";
import { ZoneSearch } from "../components/ZoneSearch";
import { useSavedZone } from "../hooks/useSavedZone";
import { useRoutePath } from "../hooks/useRoutePath";
import { useZoneStatus } from "../hooks/useZones";

export function MapView() {
  useDocumentTitle("");
  const [zone, saveZone] = useSavedZone();
  const [picking, setPicking] = useState(zone === null);
  const status = useZoneStatus(zone?.id ?? null);
  const units = useActiveUnits();
  const now = useNow();
  const routePath = useRoutePath(status.data?.route_id ?? null);

  // La zona guardada ya no existe (por ejemplo, la dieron de baja): se vuelve a pedir.
  const zoneGone = status.error instanceof ApiError && status.error.status === 404;

  const markers = useMemo<MapMarker[]>(() => {
    const list: MapMarker[] = [];
    for (const u of units.data ?? []) {
      if (u.lat === null || u.lng === null) continue;
      const stale = u.signal === "stale";
      list.push({
        id: `unit-${u.unit_id}`, lat: u.lat, lng: u.lng, kind: stale ? "unit-stale" : "unit-live",
        label: `${u.label} · ${u.route_name}${stale ? " (sin señal)" : ""}`,
      });
    }
    const s = status.data;
    if (s && s.zone_lat !== null && s.zone_lng !== null) {
      list.push({ id: `zone-${s.zone_id}`, lat: s.zone_lat, lng: s.zone_lng, kind: "zone", label: s.zone_name });
    }
    return list;
  }, [units.data, status.data]);

  // Se vuelve a enmarcar al cambiar de zona o cuando aparece el primer camión, no en cada actualización.
  const fitKey = `${zone?.id ?? "none"}:${(units.data?.length ?? 0) > 0}`;

  return (
    <div className="map-page">
      <aside className="map-side">
        {picking || zone === null || zoneGone ? (
          <ZoneSearch
            onSelect={(z) => {
              saveZone({ id: z.id, name: z.name });
              setPicking(false);
            }}
            onCancel={zone && !zoneGone ? () => setPicking(false) : undefined}
          />
        ) : (
          <div className="zone-chosen">
            <div>
              <span className="muted small">Tu zona</span>
              <h1>{zone.name}</h1>
            </div>
            <button type="button" className="link-button" onClick={() => setPicking(true)}>Cambiar</button>
          </div>
        )}

        {zone && !picking && !zoneGone && (
          <>
            {status.isPending && <Loading />}
            {status.isError && !zoneGone && (
              <Notice tone="error">
                {status.error.message}{" "}
                <button type="button" className="link-button" onClick={() => void status.refetch()}>Reintentar</button>
              </Notice>
            )}
            {status.data && <StatusCard status={status.data} now={now} />}
          </>
        )}
        {zoneGone && <Notice tone="warn">Esa colonia ya no está disponible. Elige otra.</Notice>}
      </aside>

      <div className="map-area">
        <LazyMap markers={markers} fitKey={fitKey} label="Mapa con la ubicación del camión" route={routePath} />
      </div>
    </div>
  );
}
