import L from "leaflet";
import "leaflet/dist/leaflet.css";
import { useCallback, useEffect, useRef } from "react";
import { distanceM, type LatLng } from "@/shared/geo";
import { MAP_CENTER, MAP_DEFAULT_ZOOM } from "./config";

export interface MapMarker {
  id: string;
  lat: number;
  lng: number;
  kind: "unit-live" | "unit-stale" | "zone";
  label: string;
}

const TRUCK_SVG =
  '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="1.5" y="6" width="12" height="9" rx="1.2" fill="#fff"/>' +
  '<path d="M14.5 9h4l3.5 3.5V15h-7.5z" fill="#f7eee5"/><circle cx="6.5" cy="16.5" r="2.2" fill="#2b1d21" stroke="#fff" stroke-width="1"/>' +
  '<circle cx="17.5" cy="16.5" r="2.2" fill="#2b1d21" stroke="#fff" stroke-width="1"/></svg>';

const ICONS: Record<MapMarker["kind"], { html: string; className: string }> = {
  "unit-live": { html: TRUCK_SVG, className: "map-pin map-pin-live" },
  "unit-stale": { html: TRUCK_SVG, className: "map-pin map-pin-stale" },
  zone: { html: "", className: "map-pin map-pin-zone" },
};

function makeIcon(kind: MapMarker["kind"]): L.DivIcon {
  const { html, className } = ICONS[kind];
  return L.divIcon({ html: `<span>${html}</span>`, className, iconSize: [44, 44], iconAnchor: [22, 22] });
}

/** Igual al intervalo de consulta de la API: el camión llega a cada posición justo cuando llega la siguiente. */
const GLIDE_MS = 10_000;
/** Un salto mayor que esto (cambio de recorrido, GPS recuperado) se muestra directo, sin deslizar el ícono por media ciudad. */
const MAX_GLIDE_M = 1500;

interface Entry {
  marker: L.Marker;
  kind: MapMarker["kind"];
  from: LatLng;
  to: LatLng;
  startedAt: number;
}

const prefersReducedMotion = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;

/**
 * Mapa de OpenStreetMap. Solo usa íconos propios (sin imágenes), así no depende de archivos del paquete.
 * Se vuelve a enmarcar solo cuando cambia `fitKey`, para no pelear con el usuario si mueve el mapa.
 */
export function LeafletMap({
  markers,
  fitKey,
  label,
  route = null,
}: {
  markers: MapMarker[];
  fitKey: string;
  label: string;
  /** Trazado de la ruta como puntos [latitud, longitud]. */
  route?: Array<[number, number]> | null;
}) {
  const container = useRef<HTMLDivElement>(null);
  const mapRef = useRef<L.Map | null>(null);
  const layerRef = useRef<L.LayerGroup | null>(null);
  const entries = useRef(new Map<string, Entry>());
  const frame = useRef<number | null>(null);
  const routeRef = useRef<L.Polyline | null>(null);
  const fittedFor = useRef<string | null>(null);
  const markerCount = useRef(0);

  useEffect(() => {
    if (!container.current || mapRef.current) return;
    const map = L.map(container.current, { zoomControl: true, attributionControl: true }).setView(
      MAP_CENTER,
      MAP_DEFAULT_ZOOM,
    );
    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 19,
      attribution: "© <a href='https://www.openstreetmap.org/copyright'>OpenStreetMap</a>",
    }).addTo(map);
    layerRef.current = L.layerGroup().addTo(map);
    mapRef.current = map;

    // El contenedor cambia de tamaño al girar el teléfono o abrir la hoja inferior.
    const observer = new ResizeObserver(() => map.invalidateSize());
    observer.observe(container.current);
    return () => {
      observer.disconnect();
      if (frame.current !== null) cancelAnimationFrame(frame.current);
      frame.current = null;
      entries.current.clear();
      map.remove();
      mapRef.current = null;
      layerRef.current = null;
      routeRef.current = null;
      fittedFor.current = null; // un mapa nuevo debe volver a enmarcarse
    };
  }, []);

  // Desliza los íconos que se mueven hacia su posición nueva. Un solo bucle atiende a todos y se detiene al llegar.
  const glide = useCallback(() => {
    frame.current = null;
    const now = performance.now();
    let moving = false;
    for (const e of entries.current.values()) {
      const t = Math.min((now - e.startedAt) / GLIDE_MS, 1);
      e.marker.setLatLng([e.from[0] + (e.to[0] - e.from[0]) * t, e.from[1] + (e.to[1] - e.from[1]) * t]);
      if (t < 1) moving = true;
    }
    if (moving) frame.current = requestAnimationFrame(glide);
  }, []);

  useEffect(() => {
    const map = mapRef.current;
    const layer = layerRef.current;
    if (!map || !layer) return;
    markerCount.current = markers.length;
    const seen = new Set<string>();
    const now = performance.now();
    for (const m of markers) {
      seen.add(m.id);
      const target: LatLng = [m.lat, m.lng];
      // Leaflet interpreta como HTML cualquier texto que reciba. Las etiquetas llevan nombres que vienen de la API,
      // así que se entrega un nodo de texto, que nunca se interpreta como HTML.
      const tip = document.createElement("span");
      tip.textContent = m.label;
      const current = entries.current.get(m.id);
      if (!current) {
        const marker = L.marker(target, { icon: makeIcon(m.kind), title: m.label, keyboard: false })
          .bindTooltip(tip, { direction: "top", offset: [0, -18] })
          .addTo(layer);
        entries.current.set(m.id, { marker, kind: m.kind, from: target, to: target, startedAt: now });
        continue;
      }
      current.marker.setTooltipContent(tip);
      current.marker.getElement()?.setAttribute("title", m.label);
      if (current.kind !== m.kind) {
        current.marker.setIcon(makeIcon(m.kind));
        current.kind = m.kind;
      }
      const shown = current.marker.getLatLng();
      const here: LatLng = [shown.lat, shown.lng];
      if (distanceM(current.to, target) < 1) continue;
      const jump = m.kind !== "unit-live" || prefersReducedMotion() || distanceM(here, target) > MAX_GLIDE_M;
      current.from = jump ? target : here;
      current.to = target;
      current.startedAt = now;
      if (jump) current.marker.setLatLng(target);
    }
    for (const [id, e] of entries.current) {
      if (seen.has(id)) continue;
      e.marker.remove();
      entries.current.delete(id);
    }
    if (frame.current === null) frame.current = requestAnimationFrame(glide);
    if (fittedFor.current !== fitKey && markers.length > 0) {
      fittedFor.current = fitKey;
      const bounds = L.latLngBounds(markers.map((m) => [m.lat, m.lng] as [number, number]));
      if (markers.length === 1) map.setView(bounds.getCenter(), 15);
      else map.fitBounds(bounds, { padding: [48, 48], maxZoom: 16 });
    }
  }, [markers, fitKey, glide]);

  // El trazado de la ruta va debajo de los íconos. Si no hay nada más que enmarcar, el mapa se ajusta a la línea.
  useEffect(() => {
    const map = mapRef.current;
    if (!map) return;
    routeRef.current?.remove();
    routeRef.current = null;
    if (!route || route.length < 2) return;
    routeRef.current = L.polyline(route, {
      color: "#744450", weight: 5, opacity: 0.75, dashArray: "10 8", lineJoin: "round", className: "route-line", interactive: false,
    }).addTo(map);
    if (markerCount.current === 0 && fittedFor.current !== fitKey) {
      fittedFor.current = fitKey;
      map.fitBounds(routeRef.current.getBounds(), { padding: [48, 48], maxZoom: 16 });
    }
  }, [route, fitKey]);

  return <div ref={container} className="map" role="region" aria-label={label} />;
}
