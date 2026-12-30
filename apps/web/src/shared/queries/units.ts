import { useQuery } from "@tanstack/react-query";
import type { PublicUnit } from "@contracts";
import { api } from "../api-client";

/** Unidades con recorrido abierto y su última posición. Se refresca solo cada 10 s. */
export function useActiveUnits(enabled = true) {
  return useQuery({
    queryKey: ["units", "active"],
    queryFn: () => api<PublicUnit[]>("/public/units/active", { auth: false }),
    enabled,
    refetchInterval: 10_000,
  });
}
