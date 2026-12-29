import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { ThemeProvider } from "@mui/material";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { KanbanPage } from "../pages/KanbanPage";
import { theme } from "../theme/theme";
import type { Application } from "../types/api";

function inDays(days: number): string {
  const date = new Date();
  date.setDate(date.getDate() + days);
  return date.toISOString();
}

function application(id: number, company: string, interviewAt: string | null): Application {
  return {
    id,
    company,
    position: "Stajyer",
    job_url: null,
    applied_at: "2026-12-10",
    notes: null,
    status: "interview",
    interview_at: interviewAt,
    created_at: "2026-12-10T12:00:00Z",
    updated_at: "2026-12-10T12:00:00Z",
  };
}

function json(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

function renderBoard() {
  return render(
    <ThemeProvider theme={theme}>
      <MemoryRouter>
        <KanbanPage />
      </MemoryRouter>
    </ThemeProvider>,
  );
}

describe("Yaklaşan mülakatlar", () => {
  it("sunucudan gelen sırayla şirket, kalan gün ve detay bağlantısını gösterir", async () => {
    const first = application(1, "Hepsiburada", inDays(1));
    const second = application(2, "Trendyol", inDays(9));
    vi.spyOn(globalThis, "fetch").mockImplementation(async (input) =>
      json(String(input).endsWith("/upcoming") ? [first, second] : [second, first]),
    );
    renderBoard();

    const list = await screen.findByRole("list", { name: "Yaklaşan mülakatlar" });
    const items = within(list).getAllByRole("listitem");
    expect(items).toHaveLength(2);
    expect(items[0]).toHaveTextContent("Hepsiburada");
    expect(items[0]).toHaveTextContent("yarın");
    expect(items[1]).toHaveTextContent("9 gün kaldı");
    expect(within(items[0]).getByRole("link")).toHaveAttribute("href", "/applications/1");
  });

  it("yaklaşan mülakat yoksa nasıl ekleneceğini söyler", async () => {
    vi.spyOn(globalThis, "fetch").mockImplementation(async (input) =>
      json(String(input).endsWith("/upcoming") ? [] : [application(1, "Aselsan", null)]),
    );
    renderBoard();

    expect(await screen.findByText(/Yaklaşan mülakatın yok/)).toBeInTheDocument();
  });

  it("liste yüklenemese de pano çalışır", async () => {
    vi.spyOn(globalThis, "fetch").mockImplementation(async (input) =>
      String(input).endsWith("/upcoming")
        ? json({}, 500)
        : json([application(1, "Aselsan", null)]),
    );
    renderBoard();

    expect(await screen.findByText("Yaklaşan mülakatlar yüklenemedi.")).toBeInTheDocument();
    expect(screen.getByText("Aselsan")).toBeInTheDocument();
  });

  it("kart sonuçlanınca liste yenilenir", async () => {
    const item = application(1, "Aselsan", inDays(3));
    let rejected = false;
    vi.spyOn(globalThis, "fetch").mockImplementation(async (input, init) => {
      if (init?.method === "PATCH") {
        rejected = true;
        return json({ ...item, status: "rejected" });
      }
      if (String(input).endsWith("/upcoming")) return json(rejected ? [] : [item]);
      return json([item]);
    });
    const user = userEvent.setup();
    renderBoard();

    await screen.findByRole("list", { name: "Yaklaşan mülakatlar" });
    await user.click(screen.getByRole("button", { name: "Aselsan durumunu değiştir" }));
    await user.click(await screen.findByRole("menuitem", { name: "Ret sütununa taşı" }));

    await waitFor(() =>
      expect(screen.queryByRole("list", { name: "Yaklaşan mülakatlar" })).not.toBeInTheDocument(),
    );
  });
});

describe("Yeni başvuru formu", () => {
  it("hatalı linkte istek göndermeden alanın altında uyarır", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch").mockImplementation(async () => json([]));
    const user = userEvent.setup();
    renderBoard();

    await user.click(await screen.findByRole("button", { name: "Yeni Başvuru" }));
    await user.type(screen.getByLabelText(/Şirket/), "Aselsan");
    await user.type(screen.getByLabelText(/Pozisyon/), "Stajyer");
    await user.type(screen.getByLabelText(/İlan Linki/), "ornek.com");
    await user.click(screen.getByRole("button", { name: "Başvuruyu Kaydet" }));

    expect(screen.getByLabelText(/İlan Linki/)).toHaveAccessibleDescription(
      "http:// veya https:// ile başlayan geçerli bir adres girin.",
    );
    expect(fetchSpy).not.toHaveBeenCalledWith(
      expect.anything(),
      expect.objectContaining({ method: "POST" }),
    );
  });
});
