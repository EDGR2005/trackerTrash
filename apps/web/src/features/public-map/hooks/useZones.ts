import { useQuery } from "@tanstack/react-query";
import { useEffect, useState } from "react";
import { getZoneStatus, searchZones } from "../api/zones";

export function useDebounced<T>(value: T, delayMs: number): T {
  const [debounced, setDebounced] = useState(value);
  useEffect(() => {
    const id = window.setTimeout(() => setDebounced(value), delayMs);
    return () => window.clearTimeout(id);
  }, [value, delayMs]);
  return debounced;
}

export function useZoneSearch(query: string, enabled: boolean) {
  return useQuery({
    queryKey: ["zones", "search", query],
    queryFn: () => searchZones(query),
    enabled,
    staleTime: 60_000,
  });
}

/** Estado del servicio en la zona de la persona. Se refresca solo cada 10 s. */
export function useZoneStatus(zoneId: number | null) {
  return useQuery({
    queryKey: ["zones", "status", zoneId],
    queryFn: () => getZoneStatus(zoneId as number),
    enabled: zoneId !== null,
    refetchInterval: 10_000,
  });
}
