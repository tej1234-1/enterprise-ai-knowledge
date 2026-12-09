
export const API_URL  =
  process.env.NEXT_PUBLIC_API_URL ||
  "http://127.0.0.1:1334/api/v1";

export const TOKEN_KEY = "knowledge_ai_token";

export class ApiError extends Error {
  status: number;

  constructor(message: string, status: number) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

export function getToken(): string | null {
  if (typeof window === "undefined") {
    return null;
  }

  return localStorage.getItem(TOKEN_KEY);
}

export function saveToken(token: string): void {
  localStorage.setItem(TOKEN_KEY, token);
}

export function removeToken(): void {
  localStorage.removeItem(TOKEN_KEY);
}

export async function apiFetch<T>(
  endpoint: string,
  options: RequestInit = {},
  authenticated = true
): Promise<T> {
  const headers = new Headers(options.headers);

  if (
    options.body &&
    !(options.body instanceof FormData) &&
    !headers.has("Content-Type")
  ) {
    headers.set("Content-Type", "application/json");
  }

  if (authenticated) {
    const token = getToken();

    if (token) {
      headers.set("Authorization", `Bearer ${token}`);
    }
  }

  let response: Response;

  try {
    response = await fetch(`${API_URL}${endpoint}`, {
      ...options,
      headers,
      cache: "no-store",
    });
  } catch {
    throw new ApiError(
      "Unable to connect to the backend. Check that FastAPI is running.",
      0
    );
  }

  if (!response.ok) {
    let message = `Request failed (${response.status})`;

    try {
      const data = await response.json();

      if (typeof data.detail === "string") {
        message = data.detail;
      } else if (Array.isArray(data.detail)) {
        message = data.detail
          .map((item: { msg: string }) => item.msg)
          .join(", ");
      }
    } catch {
      // Use the default error message.
    }

    if (response.status === 401 && authenticated) {
      removeToken();

      if (typeof window !== "undefined") {
        window.dispatchEvent(
          new Event("knowledge-ai:unauthorized")
        );
      }
    }

    throw new ApiError(message, response.status);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return response.json() as Promise<T>;
}

export async function apiFetchBlob(
  endpoint: string
): Promise<Blob> {
  const token = getToken();

  if (!token) {
    throw new ApiError("Authentication required", 401);
  }

  let response: Response;

  try {
    response = await fetch(`${API_URL}${endpoint}`, {
      headers: {
        Authorization: `Bearer ${token}`,
      },
      cache: "no-store",
    });
  } catch {
    throw new ApiError(
      "Unable to connect to the backend.",
      0
    );
  }

  if (response.status === 401) {
    removeToken();

    window.dispatchEvent(
      new Event("knowledge-ai:unauthorized")
    );

    throw new ApiError("Your session has expired.", 401);
  }

  if (!response.ok) {
    throw new ApiError(
      `Unable to access document (${response.status})`,
      response.status
    );
  }

  return response.blob();
}
