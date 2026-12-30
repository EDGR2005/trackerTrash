import type { RouteDetail, RouteSummary } from "@contracts";
import { api } from "@/shared/api-client";

export const getRoutes = () => api<RouteSummary[]>("/admin/routes");
export const getRoute = (routeId: number) => api<RouteDetail>(`/admin/routes/${routeId}`);

/** `path` nulo borra el trazado. El servidor valida el formato y devuelve la ruta ya guardada. */
export const saveRoutePath = (routeId: number, path: unknown | null) =>
  api<RouteDetail>(`/admin/routes/${routeId}/path`, { method: "PUT", body: { path } });
