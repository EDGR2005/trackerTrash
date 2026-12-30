import { useQuery } from "@tanstack/react-query";
import { getAssignment, getTripProgress } from "../api/operator";

/** Ruta y recorrido de hoy. Sin ruta asignada la API responde 404, y eso no mejora al reintentar. */
export function useAssignment() {
  return useQuery({ queryKey: ["operator", "assignment"], queryFn: getAssignment, refetchInterval: 30_000 });
}

export function useTripProgress(tripId: number | null, enabled: boolean) {
  return useQuery({
    queryKey: ["operator", "progress", tripId],
    queryFn: () => getTripProgress(tripId as number),
    enabled: enabled && tripId !== null,
    refetchInterval: 15_000,
  });
}
