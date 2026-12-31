/**
 * Tipos de lo que viaja entre la API y la interfaz web.
 *
 * Los tipos salen del esquema OpenAPI de la API (`generated.ts`, generado con `npm run gen:api`
 * dentro de apps/web). Este archivo solo les pone nombres cortos. No escribas aquí tipos de la API a mano:
 * si falta uno, regenera `generated.ts`.
 */
import type { components } from "./generated";

type S = components["schemas"];

// Ciudadanía
export type ZoneSummary = S["Zone"];
export type ZoneStatus = S["ZoneStatus"];
export type CitizenStatus = S["ZoneStatus"]["status"];
export type PublicUnit = S["PublicUnit"];
export type Signal = S["PublicUnit"]["signal"];
export type Category = S["Category"];
export type Tip = S["Tip"];
export type TipsResponse = S["TipsResponse"];
export type TipTopic = Tip["topic"];
export type DropOffPoint = S["DropOffPoint"];

// Sesión
export type Session = S["Session"];
export type LoginRequest = S["LoginRequestRequest"];
export type ChangePasswordRequest = S["ChangePasswordRequestRequest"];

// Operador
export type Assignment = S["Assignment"];
export type Trip = S["Trip"];
export type TripStatus = S["Trip"]["status"];
export type TripProgress = S["TripProgress"];
export type PositionBatch = S["PositionBatchRequest"];
export type PositionIn = S["PositionInRequest"];
export type IngestResult = S["IngestResult"];
export type Incident = S["Incident"];
export type IncidentCreate = S["IncidentCreateRequest"];
export type IncidentKind = S["IncidentCreateRequest"]["kind"];

// Rutas y trazados
export type RoutePathPublic = S["RoutePathPublic"];
export type RouteSummary = S["RouteSummary"];
export type RouteDetail = S["RouteDetail"];
export type RouteZonePoint = S["RouteZonePoint"];
/** GeoJSON LineString: puntos [longitud, latitud], en ese orden. */
export type LineString = S["LineString"];

// Gestión y administración
export type AdminActiveTrips = S["AdminActiveTrips"];
export type AdminTripRow = S["AdminTripRow"];

/** Cuerpo de los errores de negocio. Los errores de validación traen un objeto con los campos inválidos. */
export interface ApiError {
  detail: string;
  code:
    | "validation"
    | "not_found"
    | "forbidden"
    | "conflict"
    | "unauthorized"
    | "locked" // cuenta bloqueada temporalmente
    | "password_change_required"; // hay que cambiar la contraseña antes de seguir
}
