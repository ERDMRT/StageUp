import { ThemeProvider } from "@mui/material";
import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { App } from "../App";
import { setStoredToken } from "../api/client";
import { AuthProvider } from "../auth/AuthContext";
import { theme } from "../theme/theme";

const JOB = {
  id: "-8261895618115861951",
  title: "Yazılım Stajyeri",
  company: "Örnek A.Ş.",
  location: "İstanbul",
  snippet: "Python bilen stajyer arıyoruz",
  source: "ornek.com",
  employment_type: "Staj",
  link: "https://tr.jooble.org/jdp/1",
  updated_at: "2026-12-28",
};

function json(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

/** Verilen yanıtlarla sahte backend kurar; gönderilen istekleri döner. */
function mockBackend(overrides: Record<string, () => Response> = {}) {
  const requests: { method: string; url: string; body: unknown }[] = [];
  const routes: Record<string, () => Response> = {
    "GET /api/auth/me": () =>
      json({ id: 1, email: "ali@ornek.com", full_name: "Ali", created_at: "2026-12-28T10:00:00Z" }),
    "GET /api/jobs/availability": () => json({ available: true }),
    "GET /api/jobs": () => json({ total: 428, jobs: [JOB] }),
    "POST /api/applications": () => json({ id: 7 }, 201),
    ...overrides,
  };
  vi.spyOn(globalThis, "fetch").mockImplementation(async (input, init) => {
    const url = String(input);
    const method = init?.method ?? "GET";
    requests.push({ method, url, body: init?.body ? JSON.parse(String(init.body)) : null });
    return (routes[`${method} ${url.split("?")[0]}`] ?? (() => json([])))();
  });
  return requests;
}

function renderPage() {
  render(
    <ThemeProvider theme={theme}>
      <MemoryRouter initialEntries={["/jobs"]}>
        <AuthProvider>
          <App />
        </AuthProvider>
      </MemoryRouter>
    </ThemeProvider>,
  );
}

async function search(keywords = "yazılım stajyeri") {
  const user = userEvent.setup();
  await user.type(await screen.findByLabelText(/Anahtar Kelime/i), keywords);
  await user.click(screen.getByRole("button", { name: "Ara" }));
  return user;
}

describe("İlan arama sayfası", () => {
  beforeEach(() => setStoredToken("ornek-oturum-belirteci"));

  it("sonuçları listeler ve ilana güvenli bağlantı verir", async () => {
    const requests = mockBackend();
    renderPage();
    await search();

    const card = await screen.findByRole("article", { name: "Yazılım Stajyeri" });
    expect(card).toHaveTextContent("Örnek A.Ş. · İstanbul · 28.12.2026 · ornek.com");
    expect(screen.getByText(/428 ilandan ilk 1 tanesi/)).toBeInTheDocument();
    const link = within(card).getByRole("link", { name: "İlanı Aç" });
    expect(link).toHaveAttribute("href", JOB.link);
    expect(link).toHaveAttribute("rel", "noopener noreferrer");
    const sent = requests.find((r) => r.url.startsWith("/api/jobs?"));
    expect(new URLSearchParams(sent?.url.split("?")[1]).get("keywords")).toBe("yazılım stajyeri");
  });

  it("ilanı şirket, pozisyon ve linkiyle panoya bir kez ekler", async () => {
    const requests = mockBackend();
    renderPage();
    const user = await search();

    await user.click(await screen.findByRole("button", { name: "Başvurdum, Ekle" }));

    expect(await screen.findByRole("button", { name: "Panoda" })).toBeDisabled();
    const created = requests.filter((r) => r.method === "POST");
    expect(created).toHaveLength(1);
    expect(created[0].body).toMatchObject({
      company: "Örnek A.Ş.",
      position: "Yazılım Stajyeri",
      job_url: JOB.link,
      applied_at: expect.stringMatching(/^\d{4}-\d{2}-\d{2}$/),
    });
  });

  it("panoya ekleme başarısız olursa uyarı gösterir ve yeniden denenebilir", async () => {
    mockBackend({ "POST /api/applications": () => json({ detail: "Kaydedilemedi." }, 500) });
    renderPage();
    const user = await search();

    await user.click(await screen.findByRole("button", { name: "Başvurdum, Ekle" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("Kaydedilemedi.");
    expect(screen.getByRole("button", { name: "Başvurdum, Ekle" })).toBeEnabled();
  });

  it("servis hatasını ve boş sonucu gösterir", async () => {
    const replies = [
      () => json({ detail: "İlan aramasına şu anda ulaşılamıyor." }, 503),
      () => json({ total: 0, jobs: [] }),
    ];
    mockBackend({ "GET /api/jobs": () => replies.shift()!() });
    renderPage();
    const user = await search();
    expect(await screen.findByRole("alert")).toHaveTextContent("ulaşılamıyor");

    await user.click(screen.getByRole("button", { name: "Ara" }));

    expect(await screen.findByText(/uygun ilan bulunamadı/)).toBeInTheDocument();
    expect(screen.queryByText(/ulaşılamıyor/)).not.toBeInTheDocument();
  });

  it("anahtar kelime boşken istek göndermez", async () => {
    const requests = mockBackend();
    renderPage();
    await search("   ");

    expect(await screen.findByRole("alert")).toHaveTextContent("anahtar kelime");
    expect(requests.some((r) => r.url.startsWith("/api/jobs?"))).toBe(false);
  });

  it.each([
    [true, 1],
    [false, 0],
  ])("arama açık=%s iken menüde %i bağlantı gösterir", async (available, count) => {
    const requests = mockBackend({ "GET /api/jobs/availability": () => json({ available }) });
    renderPage();
    await screen.findByLabelText(/Anahtar Kelime/i);
    await waitFor(() =>
      expect(requests.some((r) => r.url === "/api/jobs/availability")).toBe(true),
    );

    await waitFor(() =>
      expect(screen.queryAllByRole("link", { name: "İlan Ara", hidden: true })).toHaveLength(count),
    );
  });
});
