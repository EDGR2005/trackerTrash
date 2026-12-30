import type { AdminActiveTrips } from "@contracts";
import { api } from "@/shared/api-client";

export const getActiveTrips = () => api<AdminActiveTrips>("/admin/trips/active");
