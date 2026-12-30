import { clearSession, getSession, updateSession } from "./session";

/** Error devuelto por la API, con el código de negocio cuando lo hay. */
export class ApiError extends Error {
  constructor(
    readonly status: number,
    readonly code: string | null,
    message: string,
    /** Errores por campo en las validaciones (400). */
    readonly fields: Record<string, string[]> = {},
  ) {
    super(message);
    this.name = "ApiError";
  }
}

/** No hubo respuesta: sin conexión o servidor caído. */
export class NetworkError extends Error {
  constructor() {
    super("No hay conexión con el servidor.");
    this.name = "NetworkError";
  }
}

interface Options {
  method?: "GET" | "POST" | "PUT";
  body?: unknown;
  /** Enviar el token de sesión. Falso en las consultas públicas. */
  auth?: boolean;
  signal?: AbortSignal;
  /** Tiempo máximo de espera. Con señal intermitente una petición puede quedar colgada sin fallar. */
  timeoutMs?: number;
}

const DEFAULT_TIMEOUT_MS = 20_000;

const FALLBACK: Record<number, string> = {
  400: "Los datos enviados no son válidos.",
  401: "Tu sesión no es válida. Inicia sesión de nuevo.",
  403: "No tienes permiso para hacer esto.",
  404: "No se encontró lo que buscas.",
  409: "Esa acción no se puede hacer en este momento.",
  429: "Demasiados intentos. Espera un momento.",
};

function parseError(status: number, data: unknown): ApiError {
  if (data && typeof data === "object") {
    const body = data as Record<string, unknown>;
    const detail = typeof body.detail === "string" ? body.detail : null;
    const code = typeof body.code === "string" ? body.code : null;
    const fields: Record<string, string[]> = {};
    for (const [key, value] of Object.entries(body)) {
      if (key !== "detail" && key !== "code" && Array.isArray(value)) {
        fields[key] = value.filter((v): v is string => typeof v === "string");
      }
    }
    const firstField = Object.values(fields)[0]?.[0];
    return new ApiError(status, code, detail ?? firstField ?? FALLBACK[status] ?? "Ocurrió un error.", fields);
  }
  return new ApiError(status, null, FALLBACK[status] ?? "Ocurrió un error.");
}

export async function api<T>(path: string, options: Options = {}): Promise<T> {
  const { method = "GET", body, auth = true, signal, timeoutMs = DEFAULT_TIMEOUT_MS } = options;
  const headers: Record<string, string> = { Accept: "application/json" };
  const session = auth ? getSession() : null;
  if (session) headers.Authorization = `Token ${session.token}`;
  if (body !== undefined) headers["Content-Type"] = "application/json";

  const controller = new AbortController();
  let timedOut = false;
  const timer = window.setTimeout(() => { timedOut = true; controller.abort(); }, timeoutMs);
  const forward = () => controller.abort();
  if (signal?.aborted) controller.abort();
  signal?.addEventListener("abort", forward);

  let response: Response;
  let data: unknown;
  try {
    response = await fetch(`/api${path}`, {
      method,
      headers,
      body: body === undefined ? undefined : JSON.stringify(body),
      signal: controller.signal,
    });
    if (response.status === 204) return undefined as T;
    data = await response.json().catch(() => null);
  } catch (error) {
    if (error instanceof DOMException && error.name === "AbortError" && !timedOut) throw error;
    throw new NetworkError();
  } finally {
    window.clearTimeout(timer);
    signal?.removeEventListener("abort", forward);
  }
  if (response.ok) return data as T;

  const error = parseError(response.status, data);
  if (response.status === 401 && session) clearSession(); // la sesión venció o se revocó
  if (response.status === 403 && error.code === "password_change_required") {
    updateSession({ must_change_password: true });
  }
  throw error;
}
