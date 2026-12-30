import type { Assignment, Incident, IncidentCreate, IngestResult, PositionIn, Trip, TripProgress } from "@contracts";
import { api } from "@/shared/api-client";

export const getAssignment = () => api<Assignment>("/operator/assignment");
export const getTripProgress = (tripId: number) => api<TripProgress>(`/operator/trips/${tripId}/progress`);

export const startTrip = () => api<Trip>("/operator/trips/start", { method: "POST" });
export const pauseTrip = (tripId: number) => api<Trip>(`/operator/trips/${tripId}/pause`, { method: "POST" });
export const resumeTrip = (tripId: number) => api<Trip>(`/operator/trips/${tripId}/resume`, { method: "POST" });
export const finishTrip = (tripId: number) => api<Trip>(`/operator/trips/${tripId}/finish`, { method: "POST" });

export const sendPositions = (tripId: number, positions: PositionIn[]) =>
  api<IngestResult>(`/operator/trips/${tripId}/positions`, { method: "POST", body: { positions } });

export const reportIncident = (tripId: number, body: IncidentCreate) =>
  api<Incident>(`/operator/trips/${tripId}/incidents`, { method: "POST", body });
