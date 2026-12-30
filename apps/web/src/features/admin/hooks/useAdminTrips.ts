import { useQuery } from "@tanstack/react-query";
import { getActiveTrips } from "../api/admin";

/** Recorridos de hoy con avance y señal. Se refresca solo cada 10 s. */
export function useAdminTrips() {
  return useQuery({ queryKey: ["admin", "trips"], queryFn: getActiveTrips, refetchInterval: 10_000 });
}
