import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { ThemeProvider } from "@mui/material";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { App } from "../App";
import { AuthProvider } from "../auth/AuthContext";
import { theme } from "../theme/theme";

function renderApp(initialRoute = "/login") {
  return render(
    <ThemeProvider theme={theme}>
      <MemoryRouter initialEntries={[initialRoute]}>
        <AuthProvider>
          <App />
        </AuthProvider>
      </MemoryRouter>
    </ThemeProvider>,
  );
}

describe("Kimlik doğrulama sayfaları ve korumalı rotalar", () => {
  it("oturum yokken korumalı sayfadan /login sayfasına yönlendirir", async () => {
    renderApp("/");
    expect(await screen.findByText("StageUp'a Giriş Yap")).toBeInTheDocument();
  });

  it("hatalı girişte 401 mesajını kullanıcıya gösterir", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(JSON.stringify({ detail: "E-posta ya da şifre hatalı." }), {
        status: 401,
        headers: { "Content-Type": "application/json" },
      }),
    );

    const user = userEvent.setup();
    renderApp("/login");

    await user.type(screen.getByLabelText(/E-posta Adresi/i), "test@ornek.com");
    await user.type(screen.getByLabelText(/Şifre/i), "yanlis-sifre");
    await user.click(screen.getByRole("button", { name: "Giriş Yap" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("E-posta ya da şifre hatalı.");
  });

  it("başarılı giriş sonrası Kanban panosuna yönlendirir", async () => {
    vi.spyOn(globalThis, "fetch").mockImplementation(async (input) => {
      const url = String(input);
      if (url.endsWith("/api/auth/login")) {
        return new Response(
          JSON.stringify({
            access_token: "ornek-oturum-belirteci",
            token_type: "bearer",
            expires_in: 3600,
          }),
          { status: 200, headers: { "Content-Type": "application/json" } },
        );
      }
      if (url.endsWith("/api/auth/me")) {
        return new Response(
          JSON.stringify({
            id: 1,
            email: "mucahit@ornek.com",
            full_name: "Mücahit Aydın",
            created_at: "2026-12-28T10:00:00Z",
          }),
          { status: 200, headers: { "Content-Type": "application/json" } },
        );
      }
      return new Response(JSON.stringify([]), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      });
    });

    const user = userEvent.setup();
    renderApp("/login");

    await user.type(screen.getByLabelText(/E-posta Adresi/i), "mucahit@ornek.com");
    await user.type(screen.getByLabelText(/Şifre/i), "guclu-sifre-123");
    await user.click(screen.getByRole("button", { name: "Giriş Yap" }));

    await waitFor(() => {
      expect(screen.getByRole("heading", { name: "Kanban Panosu" })).toBeInTheDocument();
    });
    expect(screen.getByText("Mücahit Aydın")).toBeInTheDocument();
  });

  it("kayıt formunda eşleşmeyen şifre uyarısı gösterir", async () => {
    const user = userEvent.setup();
    renderApp("/register");

    await user.type(screen.getByLabelText(/E-posta Adresi/i), "yeni@ornek.com");
    await user.type(screen.getByLabelText(/^Şifre \*/i), "guclu-sifre-123");
    await user.type(screen.getByLabelText(/Şifre Tekrar/i), "farkli-sifre-123");
    await user.click(screen.getByRole("button", { name: "Kayıt Ol" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("eşleşmiyor");
  });

  it("aynı e-posta ile kayıtta 409 mesajını gösterir", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(
        JSON.stringify({ detail: "Bu e-posta adresiyle kayıtlı bir hesap var." }),
        { status: 409, headers: { "Content-Type": "application/json" } },
      ),
    );

    const user = userEvent.setup();
    renderApp("/register");

    await user.type(screen.getByLabelText(/E-posta Adresi/i), "varolan@ornek.com");
    await user.type(screen.getByLabelText(/^Şifre \*/i), "guclu-sifre-123");
    await user.type(screen.getByLabelText(/Şifre Tekrar/i), "guclu-sifre-123");
    await user.click(screen.getByRole("button", { name: "Kayıt Ol" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Bu e-posta adresiyle kayıtlı bir hesap var.",
    );
  });
});
