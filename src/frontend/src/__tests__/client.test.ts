import { describe, expect, it, vi } from "vitest";
import {
  ApiError,
  TOKEN_STORAGE_KEY,
  apiRequest,
  onUnauthorized,
  setStoredToken,
} from "../api/client";

describe("apiRequest", () => {
  it("token varsa Authorization başlığını ekler", async () => {
    setStoredToken("ornek-oturum-belirteci");
    const fetchSpy = vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(JSON.stringify({ ok: true }), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      }),
    );

    const result = await apiRequest<{ ok: boolean }>("/api/auth/me");
    expect(result).toEqual({ ok: true });

    const [, init] = fetchSpy.mock.calls[0];
    const headers = init?.headers as Headers;
    expect(headers.get("Authorization")).toBe("Bearer ornek-oturum-belirteci");
  });

  it("skipAuth true olduğunda token göndermez", async () => {
    setStoredToken("ornek-oturum-belirteci");
    const fetchSpy = vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(JSON.stringify({ ok: true }), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      }),
    );

    await apiRequest("/api/auth/login", { method: "POST", body: {}, skipAuth: true });
    const [, init] = fetchSpy.mock.calls[0];
    const headers = init?.headers as Headers;
    expect(headers.get("Authorization")).toBeNull();
  });

  it("422 metin detail hatasını ApiError olarak fırlatır", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(
        JSON.stringify({
          detail: "Ret → Mülakat geçişi yapılamaz. Ret son durumdur, değiştirilemez.",
        }),
        { status: 422, headers: { "Content-Type": "application/json" } },
      ),
    );

    await expect(apiRequest("/api/applications/1/status")).rejects.toMatchObject({
      name: "ApiError",
      status: 422,
      message: "Ret → Mülakat geçişi yapılamaz. Ret son durumdur, değiştirilemez.",
    });
  });

  it("422 doğrulama listesi detail hatasını okunaklı mesaja çevirir", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(
        JSON.stringify({
          detail: [{ loc: ["body", "email"], msg: "Value error, Geçerli e-posta girin" }],
        }),
        { status: 422, headers: { "Content-Type": "application/json" } },
      ),
    );

    await expect(apiRequest("/api/auth/register")).rejects.toMatchObject({
      status: 422,
      message: "email: Geçerli e-posta girin",
    });
  });

  it("401 hatasında token'ı temizler ve dinleyiciyi çağırır", async () => {
    setStoredToken("ornek-oturum-belirteci");
    const listener = vi.fn();
    const unsubscribe = onUnauthorized(listener);

    vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(JSON.stringify({ detail: "Token geçersiz" }), {
        status: 401,
        headers: { "Content-Type": "application/json" },
      }),
    );

    await expect(apiRequest("/api/applications")).rejects.toBeInstanceOf(ApiError);
    expect(window.localStorage.getItem(TOKEN_STORAGE_KEY)).toBeNull();
    expect(listener).toHaveBeenCalledTimes(1);
    unsubscribe();
  });

  it("429 yanıtında Retry-After başlığını okur", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(JSON.stringify({ detail: "Çok fazla deneme" }), {
        status: 429,
        headers: { "Content-Type": "application/json", "Retry-After": "45" },
      }),
    );

    await expect(
      apiRequest("/api/auth/login", { method: "POST", skipAuth: true }),
    ).rejects.toMatchObject({
      status: 429,
      retryAfter: 45,
      message: "Çok fazla deneme",
    });
  });

  it("İngilizce Pydantic doğrulama mesajlarını Türkçeye çevirir", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(
        JSON.stringify({
          detail: [
            {
              loc: ["body", "email"],
              msg: "value is not a valid email address: The part after the @-sign is a special-use or reserved name that cannot be used with email.",
            },
            {
              loc: ["body", "password"],
              msg: "String should have at least 8 characters",
            },
          ],
        }),
        { status: 422, headers: { "Content-Type": "application/json" } },
      ),
    );

    await expect(apiRequest("/api/auth/register", { method: "POST" })).rejects.toMatchObject({
      status: 422,
      message:
        "email: Ayrılmış veya geçersiz bir e-posta alan adı kullandınız. • password: En az 8 karakter olmalıdır.",
    });
  });
});
