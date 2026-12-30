import { useQuery } from "@tanstack/react-query";
import type { TipTopic } from "@contracts";
import { getDropOffPoints, getGuide, getTips } from "../api/content";

// El contenido cambia poco: se guarda un rato para no volver a pedirlo al cambiar de pestaña.
const STALE = 5 * 60_000;

export const useGuide = () => useQuery({ queryKey: ["content", "guide"], queryFn: getGuide, staleTime: STALE });

export const useTips = (topic: TipTopic | "all") =>
  useQuery({ queryKey: ["content", "tips", topic], queryFn: () => getTips(topic), staleTime: STALE });

export const useDropOffPoints = () =>
  useQuery({ queryKey: ["content", "drop-off"], queryFn: getDropOffPoints, staleTime: STALE });
