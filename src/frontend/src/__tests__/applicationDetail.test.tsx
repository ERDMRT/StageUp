import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { ThemeProvider } from "@mui/material";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { ApplicationDetailPage } from "../pages/ApplicationDetailPage";
import { theme } from "../theme/theme";
import type { Application, StatusHistoryEntry } from "../types/api";

const APPLICATION: Application = {
  id: 7,
  company: "Aselsan",
  position: "Backend Stajyeri",
  job_url: "https://ornek.com/ilan/1",
  applied_at: "2026-12-10",
  notes: "FastAPI ve SQL sorulabilir",
  status: "interview",
  interview_at: null,
  created_at: "2026-12-10T12:00:00Z",
  updated_at: "2026-12-18T12:00:00Z",
};

const HISTORY: StatusHistoryEntry[] = [
  { id: 1, from_status: null, to_status: "applied", changed_at: "2026-12-10T12:00:00Z" },
  { id: 2, from_status: "applied", to_status: "interview", changed_at: "2026-12-18T12:00:00Z" },
];

type Reply = { status: number; body?: unknown };

function reply({ status, body }: Reply): Response {
  return new Response(body === undefined ? null : JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

/** Yol ve metoda göre yanıt verir; `overrides` anahtarı "METOT /yol" biçimindedir. */
function mockApi(overrides: Record<string, Reply> = {}) {
  const replies: Record<string, Reply> = {
    "GET /api/applications/7": { status: 200, body: APPLICATION },
    "GET /api/applications/7/history": { status: 200, body: HISTORY },
    ...overrides,
  };
  return vi.spyOn(globalThis, "fetch").mockImplementation(async (input, init) => {
    const key = `${init?.method ?? "GET"} ${String(input)}`;
    return reply(replies[key] ?? { status: 500 });
  });
}

function renderDetail(path = "/applications/7") {
  return render(
    <ThemeProvider theme={theme}>
      <MemoryRouter initialEntries={[path]}>
        <Routes>
          <Route path="/" element={<p>Pano sayfası</p>} />
          <Route path="/applications/:id" element={<ApplicationDetailPage />} />
        </Routes>
      </MemoryRouter>
    </ThemeProvider>,
  );
}

function sentBody(fetchSpy: ReturnType<typeof mockApi>, method: string): unknown {
  const call = fetchSpy.mock.calls.find(([, init]) => init?.method === method);
  return call ? JSON.parse(String(call[1]?.body)) : undefined;
}

describe("ApplicationDetailPage", () => {
  it("başvuruyu forma doldurur ve durumunu gösterir", async () => {
    mockApi();
    renderDetail();

    expect(await screen.findByLabelText(/Şirket/)).toHaveValue("Aselsan");
    expect(screen.getByLabelText(/Pozisyon/)).toHaveValue("Backend Stajyeri");
    expect(screen.getByLabelText(/İlan Linki/)).toHaveValue("https://ornek.com/ilan/1");
    expect(screen.getByLabelText(/Başvuru Tarihi/)).toHaveValue("2026-12-10");
    expect(screen.getByLabelText(/Notlar/)).toHaveValue("FastAPI ve SQL sorulabilir");
    expect(screen.getByTestId("application-status")).toHaveTextContent("Mülakat");
  });

  it("durum geçmişini eskiden yeniye listeler", async () => {
    mockApi();
    renderDetail();

    const timeline = await screen.findByRole("list", { name: "Durum geçmişi" });
    const items = within(timeline).getAllByRole("listitem");
    expect(items).toHaveLength(2);
    expect(items[0]).toHaveTextContent("Başvuruldu (ilk kayıt)");
    expect(items[0]).toHaveTextContent("10 Aralık 2026");
    expect(items[1]).toHaveTextContent("Başvuruldu → Mülakat");
    expect(items[1]).toHaveTextContent("18 Aralık 2026");
  });

  it("değişiklikleri PATCH ile kaydeder ve sonucu bildirir", async () => {
    const interviewAt = new Date(2027, 0, 5, 14, 0).toISOString();
    const fetchSpy = mockApi({
      "PATCH /api/applications/7": {
        status: 200,
        body: { ...APPLICATION, company: "Aselsan A.Ş.", interview_at: interviewAt },
      },
    });
    const user = userEvent.setup();
    renderDetail();

    const company = await screen.findByLabelText(/Şirket/);
    await user.clear(company);
    await user.type(company, "Aselsan A.Ş.");
    fireEvent.change(screen.getByLabelText(/Mülakat Tarihi/), {
      target: { value: "2027-01-05T14:00" },
    });
    await user.click(screen.getByRole("button", { name: "Kaydet" }));

    expect(await screen.findByText("Değişiklikler kaydedildi.")).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "Aselsan A.Ş." })).toBeInTheDocument();
    expect(sentBody(fetchSpy, "PATCH")).toEqual({
      company: "Aselsan A.Ş.",
      position: "Backend Stajyeri",
      job_url: "https://ornek.com/ilan/1",
      applied_at: "2026-12-10",
      interview_at: interviewAt,
      notes: "FastAPI ve SQL sorulabilir",
    });
  });

  it("hatalı alanda istek göndermeden alanın altında uyarır", async () => {
    const fetchSpy = mockApi();
    const user = userEvent.setup();
    renderDetail();

    await user.clear(await screen.findByLabelText(/Şirket/));
    await user.click(screen.getByRole("button", { name: "Kaydet" }));

    expect(screen.getByLabelText(/Şirket/)).toHaveAccessibleDescription("Şirket zorunludur.");
    expect(sentBody(fetchSpy, "PATCH")).toBeUndefined();
  });

  it("yarım bırakılan mülakat tarihini sessizce silmek yerine uyarır", async () => {
    const fetchSpy = mockApi();
    const user = userEvent.setup();
    renderDetail();

    // Tarayıcı, saati girilmemiş tarihin değerini boş verir ve `badInput` ile bildirir (jsdom bunu yapmaz).
    const interview = await screen.findByLabelText(/Mülakat Tarihi/);
    Object.defineProperty(interview, "validity", { value: { badInput: true } });
    await user.click(screen.getByRole("button", { name: "Kaydet" }));

    expect(interview).toHaveAccessibleDescription("Tarihi ve saati eksiksiz girin.");
    expect(sentBody(fetchSpy, "PATCH")).toBeUndefined();
  });

  it("sunucu 422 dönerse mesajı gösterir ve yazılanları silmez", async () => {
    mockApi({
      "PATCH /api/applications/7": {
        status: 422,
        body: { detail: [{ loc: ["body", "job_url"], msg: "Geçerli bir http ya da https adresi girin." }] },
      },
    });
    const user = userEvent.setup();
    renderDetail();

    const position = await screen.findByLabelText(/Pozisyon/);
    await user.clear(position);
    await user.type(position, "Yazılım Stajyeri");
    await user.click(screen.getByRole("button", { name: "Kaydet" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Geçerli bir http ya da https adresi girin.",
    );
    expect(position).toHaveValue("Yazılım Stajyeri");
  });

  it("Vazgeç, formu kayıtlı haline döndürür", async () => {
    mockApi();
    const user = userEvent.setup();
    renderDetail();

    await user.type(await screen.findByLabelText(/Şirket/), " değişti");
    await user.click(screen.getByRole("button", { name: "Vazgeç" }));

    expect(screen.getByLabelText(/Şirket/)).toHaveValue("Aselsan");
  });

  it("Vazgeç, yarım bırakılan tarihi de temizler", async () => {
    mockApi();
    const user = userEvent.setup();
    renderDetail();

    // Yarım tarihin React'teki değeri zaten boştur; yalnızca alanın yeniden kurulması ekranı temizler.
    const incomplete = await screen.findByLabelText(/Mülakat Tarihi/);
    await user.click(screen.getByRole("button", { name: "Vazgeç" }));

    expect(incomplete).not.toBeInTheDocument();
    expect(screen.getByLabelText(/Mülakat Tarihi/)).toHaveValue("");
  });

  it("silmeden önce onay ister; vazgeçilirse silmez", async () => {
    const fetchSpy = mockApi();
    const user = userEvent.setup();
    renderDetail();

    await user.click(await screen.findByRole("button", { name: "Başvuruyu Sil" }));
    const dialog = await screen.findByRole("dialog");
    expect(dialog).toHaveTextContent("Aselsan");
    await user.click(within(dialog).getByRole("button", { name: "Vazgeç" }));

    await waitFor(() => expect(screen.queryByRole("dialog")).not.toBeInTheDocument());
    expect(fetchSpy).not.toHaveBeenCalledWith(
      expect.anything(),
      expect.objectContaining({ method: "DELETE" }),
    );
  });

  it("onaylanınca DELETE gönderir ve panoya döner", async () => {
    const fetchSpy = mockApi({ "DELETE /api/applications/7": { status: 204 } });
    const user = userEvent.setup();
    renderDetail();

    await user.click(await screen.findByRole("button", { name: "Başvuruyu Sil" }));
    await user.click(await screen.findByRole("button", { name: "Evet, Sil" }));

    expect(await screen.findByText("Pano sayfası")).toBeInTheDocument();
    expect(fetchSpy).toHaveBeenCalledWith(
      "/api/applications/7",
      expect.objectContaining({ method: "DELETE" }),
    );
  });

  it("silme başarısız olursa hatayı gösterir ve sayfada kalır", async () => {
    mockApi({ "DELETE /api/applications/7": { status: 500 } });
    const user = userEvent.setup();
    renderDetail();

    await user.click(await screen.findByRole("button", { name: "Başvuruyu Sil" }));
    await user.click(await screen.findByRole("button", { name: "Evet, Sil" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("Sunucu hatası oluştu");
    expect(screen.getByRole("dialog")).toBeInTheDocument();
  });

  it("başvuru yoksa ya da başkasınınsa bulunamadı mesajı gösterir", async () => {
    mockApi({
      "GET /api/applications/7": { status: 404, body: { detail: "Başvuru bulunamadı." } },
      "GET /api/applications/7/history": { status: 404, body: { detail: "Başvuru bulunamadı." } },
    });
    renderDetail();

    expect(await screen.findByText("Başvuru bulunamadı.")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Panoya Dön" })).toHaveAttribute("href", "/");
    expect(screen.queryByLabelText(/Şirket/)).not.toBeInTheDocument();
  });

  it("adresteki numara geçersizse sunucuya istek göndermez", async () => {
    const fetchSpy = mockApi();
    renderDetail("/applications/abc");

    expect(await screen.findByText("Başvuru bulunamadı.")).toBeInTheDocument();
    expect(fetchSpy).not.toHaveBeenCalled();
  });

  it("geçmiş yüklenemezse form yine kullanılabilir", async () => {
    mockApi({ "GET /api/applications/7/history": { status: 500 } });
    renderDetail();

    expect(await screen.findByLabelText(/Şirket/)).toHaveValue("Aselsan");
    expect(await screen.findByText("Durum geçmişi yüklenemedi.")).toBeInTheDocument();
  });
});
