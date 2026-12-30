import { useQuery } from "@tanstack/react-query";
import { useMemo } from "react";
import type { RoutePathPublic } from "@contracts";
import { api } from "@/shared/api-client";

/** El trazado casi no cambia: se pide una vez y se conserva unos minutos, no con cada actualización del estado. */
export function useRoutePath(routeId: number | null): Array<[number, number]> | null {
  const query = useQuery({
    queryKey: ["routes", "path", routeId],
    queryFn: () => api<RoutePathPublic>(`/public/routes/${routeId}/path`, { auth: false }),
    enabled: routeId !== null,
    staleTime: 5 * 60_000,
  });
  const coordinates = query.data?.path?.coordinates;
  // GeoJSON viene como [longitud, latitud]; el mapa usa [latitud, longitud].
  return useMemo(() => (coordinates ? coordinates.map(([lng, lat]) => [lat!, lng!] as [number, number]) : null), [coordinates]);
}
