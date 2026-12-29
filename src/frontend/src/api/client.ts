export const TOKEN_STORAGE_KEY = "stageup_access_token";

type UnauthorizedListener = () => void;

const unauthorizedListeners = new Set<UnauthorizedListener>();

export function onUnauthorized(listener: UnauthorizedListener): () => void {
  unauthorizedListeners.add(listener);
  return () => {
    unauthorizedListeners.delete(listener);
  };
}

export function getStoredToken(): string | null {
  try {
    return window.localStorage.getItem(TOKEN_STORAGE_KEY);
  } catch {
    return null;
  }
}

export function setStoredToken(token: string | null): void {
  try {
    if (token) {
      window.localStorage.setItem(TOKEN_STORAGE_KEY, token);
    } else {
      window.localStorage.removeItem(TOKEN_STORAGE_KEY);
    }
  } catch {
    // localStorage erişilemiyorsa oturum yalnızca bellekte tutulur.
  }
}

export class ApiError extends Error {
  status: number;
  retryAfter: number | null;

  constructor(status: number, message: string, retryAfter: number | null = null) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.retryAfter = retryAfter;
  }
}

interface ValidationDetailItem {
  loc?: Array<string | number>;
  msg?: string;
}

function translateValidationMessage(rawMessage: string): string {
  const cleaned = rawMessage.replace(/^Value error,\s*/i, "").trim();
  if (/special-use or reserved name/i.test(cleaned)) {
    return "Ayrılmış veya geçersiz bir e-posta alan adı kullandınız.";
  }
  if (/not a valid email address/i.test(cleaned)) {
    return "Geçerli bir e-posta adresi girin.";
  }
  if (/^Field required$/i.test(cleaned)) {
    return "Bu alan zorunludur.";
  }
  const minMatch = cleaned.match(/String should have at least (\d+) characters?/i);
  if (minMatch) {
    return `En az ${minMatch[1]} karakter olmalıdır.`;
  }
  const maxMatch = cleaned.match(/String should have at most (\d+) characters?/i);
  if (maxMatch) {
    return `En fazla ${maxMatch[1]} karakter olabilir.`;
  }
  return cleaned || "Geçersiz değer";
}

function parseErrorMessage(body: unknown, status: number): string {
  if (body && typeof body === "object" && "detail" in body) {
    const detail = (body as { detail: unknown }).detail;
    if (typeof detail === "string" && detail.trim()) {
      return detail;
    }
    if (Array.isArray(detail)) {
      const messages = (detail as ValidationDetailItem[])
        .map((item) => {
          const field = item.loc?.filter((part) => part !== "body").join(".");
          const msg = translateValidationMessage(item.msg ?? "");
          return field ? `${field}: ${msg}` : msg;
        })
        .filter(Boolean);
      if (messages.length > 0) {
        return messages.join(" • ");
      }
    }
  }

  if (status === 401) return "Oturumunuz geçersiz veya süresi dolmuş. Lütfen tekrar giriş yapın.";
  if (status === 404) return "İstenen kayıt bulunamadı.";
  if (status === 409) return "Bu işlem mevcut kayıtla çakışıyor.";
  if (status === 429) return "Çok fazla istek gönderdiniz. Lütfen bir süre sonra tekrar deneyin.";
  if (status >= 500) return "Sunucu hatası oluştu. Lütfen daha sonra tekrar deneyin.";
  return `İstek başarısız oldu (${status}).`;
}

function parseRetryAfter(headerValue: string | null): number | null {
  if (!headerValue) return null;
  const seconds = Number(headerValue);
  return Number.isFinite(seconds) && seconds > 0 ? Math.ceil(seconds) : null;
}

export interface RequestOptions extends Omit<RequestInit, "body"> {
  body?: unknown;
  skipAuth?: boolean;
}

export async function apiRequest<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const { body, headers: customHeaders, skipAuth = false, ...rest } = options;
  const headers = new Headers(customHeaders);

  if (body !== undefined && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  const token = skipAuth ? null : getStoredToken();
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  let response: Response;
  try {
    response = await fetch(path, {
      ...rest,
      headers,
      body: body !== undefined ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new ApiError(0, "Sunucuya bağlanılamadı. İnternet bağlantınızı kontrol edip tekrar deneyin.");
  }

  if (!response.ok) {
    let errorBody: unknown = null;
    try {
      errorBody = await response.json();
    } catch {
      errorBody = null;
    }

    if (response.status === 401 && !skipAuth) {
      setStoredToken(null);
      unauthorizedListeners.forEach((listener) => listener());
    }

    const message = parseErrorMessage(errorBody, response.status);
    const retryAfter = parseRetryAfter(response.headers.get("Retry-After"));
    throw new ApiError(response.status, message, retryAfter);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return (await response.json()) as T;
}
