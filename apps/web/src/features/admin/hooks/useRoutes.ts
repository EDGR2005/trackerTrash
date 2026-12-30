import { useQuery } from "@tanstack/react-query";
import { getRoute, getRoutes } from "../api/routes";

export const useRoutes = () => useQuery({ queryKey: ["admin", "routes"], queryFn: getRoutes });

export const useRoute = (routeId: number) =>
  useQuery({ queryKey: ["admin", "route", routeId], queryFn: () => getRoute(routeId), enabled: Number.isFinite(routeId) });
