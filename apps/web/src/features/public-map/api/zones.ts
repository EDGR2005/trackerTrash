import type { ZoneStatus, ZoneSummary } from "@contracts";
import { api } from "@/shared/api-client";

export const searchZones = (query: string) =>
  api<ZoneSummary[]>(`/public/zones?query=${encodeURIComponent(query)}`, { auth: false });

export const getZoneStatus = (zoneId: number) => api<ZoneStatus>(`/public/zones/${zoneId}/status`, { auth: false, timeoutMs: 12_000 });
