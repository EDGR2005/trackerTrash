/** Centro por defecto del mapa si todavía no hay zona ni camión: configurable con VITE_MAP_CENTER="lat,lng". */
function parseCenter(value: string | undefined): [number, number] {
  const parts = (value ?? "").split(",").map((p) => Number(p.trim()));
  return parts.length === 2 && parts.every(Number.isFinite) ? [parts[0]!, parts[1]!] : [23.6345, -102.5528];
}

export const MAP_CENTER: [number, number] = parseCenter(import.meta.env.VITE_MAP_CENTER as string | undefined);
/** Zoom del mapa cuando no hay nada que enmarcar. Con el centro por defecto del país, 5 muestra todo México. */
export const MAP_DEFAULT_ZOOM = import.meta.env.VITE_MAP_CENTER ? 13 : 5;
