const base = import.meta.env.VITE_API_BASE_URL?.replace(/\/$/, "");

export class ApiError extends Error {
  constructor(
    message: string,
    public readonly status: number,
    public readonly body?: unknown,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

/** Transport only. Endpoint schemas must follow Rith's openapi.yaml. */
export async function apiRequest<T>(
  path: string,
  init: RequestInit = {},
): Promise<T> {
  if (!base) {
    throw new ApiError("API base URL is not configured.", 0);
  }

  const headers = new Headers(init.headers);
  headers.set("Accept", "application/json");

  if (init.body !== undefined) {
    headers.set("Content-Type", "application/json");
  }

  const response = await fetch(`${base}${path}`, {
    ...init,
    headers,
  });

  const raw = await response.text();
  let body: unknown;

  try {
    body = raw ? JSON.parse(raw) : undefined;
  } catch {
    body = raw;
  }

  if (!response.ok) {
    throw new ApiError(
      `Request failed (${response.status}).`,
      response.status,
      body,
    );
  }

  return body as T;
}