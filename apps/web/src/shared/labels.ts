import type { AdminTripRow, CitizenStatus, IncidentKind, TipTopic, TripStatus } from "@contracts";

export type Tone = "ok" | "warn" | "bad" | "muted";

/** Texto que ve el ciudadano para cada estado de su zona. */
export const CITIZEN_STATUS: Record<CitizenStatus, { label: string; tone: Tone; hint: string }> = {
  not_started: { label: "Aún no inicia", tone: "muted", hint: "El recorrido de hoy todavía no comienza." },
  on_the_way: { label: "En camino", tone: "ok", hint: "El camión viene hacia tu zona." },
  approaching: { label: "Próximo", tone: "ok", hint: "El camión está por llegar. Prepara tus residuos." },
  in_zone: { label: "Atendiendo tu zona", tone: "ok", hint: "El camión está pasando por tu zona ahora." },
  passed: { label: "Ya pasó", tone: "muted", hint: "El camión ya pasó por tu zona hoy." },
  paused: { label: "Recorrido en pausa", tone: "warn", hint: "El recorrido está detenido por el momento." },
  no_signal: { label: "Sin señal", tone: "warn", hint: "No recibimos la ubicación del camión. No sabemos dónde está." },
};

/** Pasos que se muestran en la barra del estado. */
export const STEPS: ReadonlyArray<{ key: CitizenStatus; label: string }> = [
  { key: "on_the_way", label: "En camino" },
  { key: "approaching", label: "Próximo" },
  { key: "in_zone", label: "En tu zona" },
  { key: "passed", label: "Ya pasó" },
];

export const TRIP_STATUS: Record<TripStatus | AdminTripRow["status"], { label: string; tone: Tone }> = {
  scheduled: { label: "Programado", tone: "muted" },
  active: { label: "Activo", tone: "ok" },
  paused: { label: "En pausa", tone: "warn" },
  finished: { label: "Finalizado", tone: "muted" },
  cancelled: { label: "Cancelado", tone: "muted" },
  unassigned_trip: { label: "Sin iniciar", tone: "muted" },
};

export const INCIDENT_KINDS: ReadonlyArray<{ value: IncidentKind; label: string }> = [
  { value: "breakdown", label: "Falla del camión" },
  { value: "blocked", label: "Calle bloqueada" },
  { value: "traffic", label: "Tráfico" },
  { value: "weather", label: "Clima" },
  { value: "other", label: "Otra" },
];

export const TIP_TOPICS: ReadonlyArray<{ value: TipTopic | "all"; label: string }> = [
  { value: "all", label: "Todos" },
  { value: "home", label: "Hogar" },
  { value: "water", label: "Agua" },
  { value: "shopping", label: "Compras" },
  { value: "compost", label: "Composta" },
  { value: "other", label: "Otros" },
];

/** Íconos de la guía de separación, por identificador de categoría. */
export const CATEGORY_ICON: Record<string, string> = {
  organica: "🍎",
  reciclable: "📦",
  "no-reciclable": "🗑️",
  especial: "🔋",
};
