import L from "leaflet";
import "leaflet/dist/leaflet.css";
import { useEffect, useRef } from "react";
import type { RouteZonePoint } from "@contracts";
import { MAP_CENTER, MAP_DEFAULT_ZOOM } from "@/shared/map/config";
import type { LatLng } from "@/shared/geo";

function zoneIcon(order: number): L.DivIcon {
  return L.divIcon({
    html: `<span>${order + 1}</span>`, className: "map-pin map-pin-zone-num", iconSize: [30, 30], iconAnchor: [15, 15],
  });
}

function vertexIcon(index: number, total: number, selected: boolean): L.DivIcon {
  const kind = index === 0 ? " route-vertex-start" : index === total - 1 ? " route-vertex-end" : "";
  return L.divIcon({
    html: "<span></span>", className: `route-vertex${kind}${selected ? " route-vertex-selected" : ""}`,
    iconSize: [22, 22], iconAnchor: [11, 11],
  });
}

/**
 * Mapa para dibujar el trazado: un clic agrega un punto al final, los puntos se arrastran para moverlos
 * y un clic sobre uno lo selecciona. Las zonas de la ruta se muestran numeradas como guía.
 */
export function RouteEditorMap({
  zones,
  points,
  selected,
  onAdd,
  onMove,
  onSelect,
  fitKey = 0,
}: {
  zones: RouteZonePoint[];
  points: LatLng[];
  selected: number | null;
  onAdd: (point: LatLng) => void;
  onMove: (index: number, point: LatLng) => void;
  onSelect: (index: number | null) => void;
  /** Al cambiar, el mapa se vuelve a enmarcar sobre el trazado (por ejemplo, tras importar). */
  fitKey?: number;
}) {
  const container = useRef<HTMLDivElement>(null);
  const mapRef = useRef<L.Map | null>(null);
  const zoneLayer = useRef<L.LayerGroup | null>(null);
  const lineLayer = useRef<L.LayerGroup | null>(null);
  const fitted = useRef(false);
  // Los manejadores del mapa se crean una vez; estas referencias les dan siempre la versión más reciente.
  const handlers = useRef({ onAdd, onMove, onSelect });
  handlers.current = { onAdd, onMove, onSelect };

  useEffect(() => {
    if (!container.current || mapRef.current) return;
    const map = L.map(container.current, { doubleClickZoom: false }).setView(MAP_CENTER, MAP_DEFAULT_ZOOM);
    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 19, attribution: "© <a href='https://www.openstreetmap.org/copyright'>OpenStreetMap</a>",
    }).addTo(map);
    zoneLayer.current = L.layerGroup().addTo(map);
    lineLayer.current = L.layerGroup().addTo(map);
    map.on("click", (e: L.LeafletMouseEvent) => handlers.current.onAdd([e.latlng.lat, e.latlng.lng]));
    mapRef.current = map;
    const observer = new ResizeObserver(() => map.invalidateSize());
    observer.observe(container.current);
    return () => {
      observer.disconnect();
      map.remove();
      mapRef.current = null;
      zoneLayer.current = null;
      lineLayer.current = null;
      fitted.current = false;
    };
  }, []);

  useEffect(() => {
    const layer = zoneLayer.current;
    if (!layer) return;
    layer.clearLayers();
    for (const z of zones) {
      if (z.lat === null || z.lng === null) continue;
      const tip = document.createElement("span");
      tip.textContent = `${z.order + 1}. ${z.name}`; // texto, no HTML: el nombre viene de la API
      L.marker([z.lat, z.lng], { icon: zoneIcon(z.order), interactive: true, keyboard: false, zIndexOffset: -100 })
        .bindTooltip(tip, { direction: "top", offset: [0, -12] })
        .addTo(layer);
    }
  }, [zones]);

  useEffect(() => {
    const layer = lineLayer.current;
    const map = mapRef.current;
    if (!layer || !map) return;
    layer.clearLayers();
    if (points.length >= 2) {
      L.polyline(points, { color: "#744450", weight: 5, opacity: 0.8, dashArray: "10 8", className: "route-line", interactive: false }).addTo(layer);
    }
    points.forEach((point, index) => {
      const marker = L.marker(point, { icon: vertexIcon(index, points.length, index === selected), draggable: true, keyboard: false });
      marker.on("click", () => handlers.current.onSelect(index));
      marker.on("dragend", () => {
        const { lat, lng } = marker.getLatLng();
        handlers.current.onMove(index, [lat, lng]);
      });
      marker.addTo(layer);
    });
  }, [points, selected]);

  // Se enmarca una sola vez al abrir: lo que ya hay, o las zonas.
  useEffect(() => {
    const map = mapRef.current;
    if (!map || fitted.current) return;
    const all: LatLng[] = [...points, ...zones.flatMap((z) => (z.lat !== null && z.lng !== null ? [[z.lat, z.lng] as LatLng] : []))];
    if (all.length === 0) return;
    fitted.current = true;
    map.fitBounds(L.latLngBounds(all), { padding: [48, 48], maxZoom: 16 });
  }, [points, zones]);

  const pointsRef = useRef(points);
  pointsRef.current = points;
  useEffect(() => {
    const map = mapRef.current;
    if (!map || fitKey === 0 || pointsRef.current.length === 0) return;
    map.fitBounds(L.latLngBounds(pointsRef.current), { padding: [48, 48], maxZoom: 16 });
  }, [fitKey]);

  return <div ref={container} className="map editor-map" role="application" aria-label="Mapa para dibujar el trazado de la ruta" />;
}
