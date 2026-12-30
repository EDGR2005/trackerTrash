import type { LatLng } from "@/shared/geo";

/**
 * Lee un GeoJSON (LineString, Feature, FeatureCollection con una línea) o una lista de [longitud, latitud]
 * y devuelve los puntos como [latitud, longitud]. Sirve para ver el trazado en el mapa antes de guardarlo;
 * el servidor vuelve a validarlo y es quien decide.
 */
export function parseRouteGeoJson(text: string): LatLng[] {
  let data: unknown;
  try {
    data = JSON.parse(text);
  } catch {
    throw new Error("El texto no es un JSON válido. Pega el contenido completo del archivo GeoJSON.");
  }
  const raw = lineCoordinates(data);
  if (!Array.isArray(raw)) throw new Error("No se encontró una línea con coordenadas.");

  const points: LatLng[] = [];
  raw.forEach((item, index) => {
    const lng = Array.isArray(item) ? item[0] : undefined;
    const lat = Array.isArray(item) ? item[1] : undefined;
    if (typeof lng !== "number" || typeof lat !== "number" || !Number.isFinite(lng) || !Number.isFinite(lat)) {
      throw new Error(`El punto ${index + 1} no es una pareja [longitud, latitud].`);
    }
    if (lng < -180 || lng > 180 || lat < -90 || lat > 90) {
      throw new Error(`El punto ${index + 1} está fuera de rango. Revisa que el orden sea [longitud, latitud].`);
    }
    const last = points[points.length - 1];
    if (!last || last[0] !== lat || last[1] !== lng) points.push([lat, lng]);
  });
  if (points.length < 2) throw new Error("La línea necesita al menos 2 puntos distintos.");
  return points;
}

function lineCoordinates(data: unknown): unknown {
  if (Array.isArray(data)) return data;
  if (!data || typeof data !== "object") throw new Error("Formato no reconocido.");
  const obj = data as { type?: string; coordinates?: unknown; geometry?: unknown; features?: unknown };
  switch (obj.type) {
    case "LineString":
      return obj.coordinates;
    case "Feature":
      return lineCoordinates(obj.geometry);
    case "FeatureCollection": {
      const lines = (Array.isArray(obj.features) ? obj.features : []).filter(
        (f): f is { geometry: { type: string; coordinates: unknown } } =>
          !!f && typeof f === "object" && (f as { geometry?: { type?: string } }).geometry?.type === "LineString",
      );
      if (lines.length !== 1) throw new Error(`El archivo trae ${lines.length} líneas y se necesita exactamente una.`);
      return lines[0]!.geometry.coordinates;
    }
    default:
      throw new Error(`El tipo ${obj.type ?? "desconocido"} no sirve: el trazado debe ser una sola línea (LineString).`);
  }
}

/** Los puntos del editor [lat, lng] como el LineString que espera el servidor. */
export function toLineString(points: LatLng[]) {
  return { type: "LineString" as const, coordinates: points.map(([lat, lng]) => [lng, lat]) };
}
