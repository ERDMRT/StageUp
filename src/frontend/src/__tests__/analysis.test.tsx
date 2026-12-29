import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { ThemeProvider } from "@mui/material";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { JobAnalysisPage } from "../pages/JobAnalysisPage";
import { theme } from "../theme/theme";
import type { AnalysisResponse, Application, Skill } from "../types/api";

const SAMPLE_APPS: Application[] = [
  {
    id: 10,
    company: "Hepsiburada",
    position: "Backend Stajyeri",
    job_url: null,
    applied_at: "2026-12-10",
    notes: null,
    status: "interview",
    created_at: "2026-12-10T10:00:00Z",
    updated_at: "2026-12-10T10:00:00Z",
  },
];

const SAMPLE_SKILLS: Skill[] = [
  {
    id: 1,
    name: "Python",
    level: "intermediate",
    created_at: "2026-12-10T10:00:00Z",
  },
];

const SAMPLE_ANALYSIS: AnalysisResponse = {
  id: 5,
  application_id: 10,
  position: "Backend Geliştirici Stajyeri",
  experience: "En az 3 ay proje deneyimi",
  required_skills: ["Python", "SQL"],
  preferred_skills: ["Docker"],
  match_score: 50,
  matched_skills: ["Python"],
  missing_skills: ["SQL", "Docker"],
  created_at: "2026-12-28T10:00:00Z",
};

function renderPage(initialRoute = "/analyses") {
  return render(
    <ThemeProvider theme={theme}>
      <MemoryRouter initialEntries={[initialRoute]}>
        <JobAnalysisPage />
      </MemoryRouter>
    </ThemeProvider>,
  );
}

describe("JobAnalysisPage", () => {
  it("ilan analizi yapar ve uyum yüzdesi ile yetenek çiplerini gösterir", async () => {
    const fetchSpy = vi
      .spyOn(globalThis, "fetch")
      .mockImplementation(async (input, init) => {
        const url = String(input);
        if (url.endsWith("/api/applications")) {
          return new Response(JSON.stringify(SAMPLE_APPS), {
            status: 200,
            headers: { "Content-Type": "application/json" },
          });
        }
        if (url.endsWith("/api/skills")) {
          return new Response(JSON.stringify(SAMPLE_SKILLS), {
            status: 200,
            headers: { "Content-Type": "application/json" },
          });
        }
        if (url.endsWith("/api/analyses") && init?.method === "POST") {
          return new Response(JSON.stringify(SAMPLE_ANALYSIS), {
            status: 201,
            headers: { "Content-Type": "application/json" },
          });
        }
        return new Response(JSON.stringify([]), {
          status: 200,
          headers: { "Content-Type": "application/json" },
        });
      });

    const user = userEvent.setup();
    renderPage("/analyses?applicationId=10");

    await user.type(
      screen.getByLabelText(/İlan Metni/i),
      "Backend stajyeri arıyoruz. Python ve SQL zorunlu, Docker tercih edilir.",
    );
    await user.click(screen.getByRole("button", { name: "Analiz Et" }));

    const resultCard = await screen.findByTestId("analysis-result-card");
    expect(within(resultCard).getByText("%50")).toBeInTheDocument();
    expect(
      within(resultCard).getByRole("progressbar", { name: "Uyum yüzdesi %50" }),
    ).toBeInTheDocument();

    const matchedList = within(resultCard).getByTestId("matched-skills-list");
    expect(within(matchedList).getByText("Python")).toBeInTheDocument();

    const missingList = within(resultCard).getByTestId("missing-skills-list");
    expect(within(missingList).getByText("SQL (Zorunlu)")).toBeInTheDocument();
    expect(within(missingList).getByText("Docker (Tercih)")).toBeInTheDocument();

    expect(fetchSpy).toHaveBeenCalledWith(
      "/api/analyses",
      expect.objectContaining({
        method: "POST",
        body: expect.stringContaining('"application_id":10'),
      }),
    );
  });

  it("503 hatasında anlaşılır Türkçe uyarı gösterir", async () => {
    vi.spyOn(globalThis, "fetch").mockImplementation(async (input, init) => {
      const url = String(input);
      if (url.endsWith("/api/analyses") && init?.method === "POST") {
        return new Response(
          JSON.stringify({
            detail:
              "Analiz servisine şu anda ulaşılamıyor. Lütfen biraz sonra tekrar deneyin.",
          }),
          { status: 503, headers: { "Content-Type": "application/json" } },
        );
      }
      return new Response(JSON.stringify([]), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      });
    });

    const user = userEvent.setup();
    renderPage();

    await user.type(screen.getByLabelText(/İlan Metni/i), "Test ilanı");
    await user.click(screen.getByRole("button", { name: "Analiz Et" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Analiz servisine şu anda ulaşılamıyor",
    );
  });

  it("yetenek ekleme ve 409 tekrar ekleme hatasını yönetir", async () => {
    let added = false;
    vi.spyOn(globalThis, "fetch").mockImplementation(async (input, init) => {
      const url = String(input);
      if (url.endsWith("/api/skills") && init?.method === "POST") {
        if (added) {
          return new Response(
            JSON.stringify({ detail: "Bu yetenek profilinizde zaten var." }),
            { status: 409, headers: { "Content-Type": "application/json" } },
          );
        }
        added = true;
        return new Response(
          JSON.stringify({
            id: 2,
            name: "FastAPI",
            level: null,
            created_at: "2026-12-28T10:00:00Z",
          }),
          { status: 201, headers: { "Content-Type": "application/json" } },
        );
      }
      return new Response(JSON.stringify([]), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      });
    });

    const user = userEvent.setup();
    renderPage();

    const skillInput = screen.getByLabelText(/Yetenek Adı/i);
    await user.type(skillInput, "FastAPI");
    await user.click(screen.getByRole("button", { name: "Ekle" }));
    expect(await screen.findByText("FastAPI")).toBeInTheDocument();

    await user.type(skillInput, "FastAPI");
    await user.click(screen.getByRole("button", { name: "Ekle" }));
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Bu yetenek profilinizde zaten var.",
    );
  });

  it("match_score null döndüğünde bilgilendirici mesaj gösterir", async () => {
    vi.spyOn(globalThis, "fetch").mockImplementation(async (input, init) => {
      const url = String(input);
      if (url.endsWith("/api/analyses") && init?.method === "POST") {
        return new Response(
          JSON.stringify({
            ...SAMPLE_ANALYSIS,
            application_id: null,
            required_skills: [],
            preferred_skills: [],
            match_score: null,
            matched_skills: [],
            missing_skills: [],
          }),
          { status: 201, headers: { "Content-Type": "application/json" } },
        );
      }
      return new Response(JSON.stringify([]), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      });
    });

    const user = userEvent.setup();
    renderPage();

    await user.type(screen.getByLabelText(/İlan Metni/i), "Genel başvuru ilanı.");
    await user.click(screen.getByRole("button", { name: "Analiz Et" }));

    expect(
      await screen.findByText(/uyum yüzdesi hesaplanamadı/i),
    ).toBeInTheDocument();
  });

  it("başvuru listesi yüklenemezse uyarı gösterir ve application_id null gönderir", async () => {
    const fetchSpy = vi
      .spyOn(globalThis, "fetch")
      .mockImplementation(async (input, init) => {
        const url = String(input);
        if (url.endsWith("/api/applications")) {
          return new Response(JSON.stringify({ detail: "Sunucu hatası" }), {
            status: 500,
            headers: { "Content-Type": "application/json" },
          });
        }
        if (url.endsWith("/api/analyses") && init?.method === "POST") {
          return new Response(
            JSON.stringify({ ...SAMPLE_ANALYSIS, application_id: null }),
            { status: 201, headers: { "Content-Type": "application/json" } },
          );
        }
        return new Response(JSON.stringify([]), {
          status: 200,
          headers: { "Content-Type": "application/json" },
        });
      });

    const user = userEvent.setup();
    renderPage("/analyses?applicationId=10");

    expect(
      await screen.findByText(/Başvuru listesi yüklenemedi/i),
    ).toBeInTheDocument();

    await user.type(screen.getByLabelText(/İlan Metni/i), "Backend ilanı");
    await user.click(screen.getByRole("button", { name: "Analiz Et" }));

    await screen.findByTestId("analysis-result-card");
    expect(fetchSpy).toHaveBeenCalledWith(
      "/api/analyses",
      expect.objectContaining({
        method: "POST",
        body: expect.stringContaining('"application_id":null'),
      }),
    );
  });

  it("yeni analiz hata verince önceki analiz sonucunu temizler", async () => {
    let callCount = 0;
    vi.spyOn(globalThis, "fetch").mockImplementation(async (input, init) => {
      const url = String(input);
      if (url.endsWith("/api/analyses") && init?.method === "POST") {
        callCount += 1;
        if (callCount === 1) {
          return new Response(
            JSON.stringify({ ...SAMPLE_ANALYSIS, application_id: null }),
            { status: 201, headers: { "Content-Type": "application/json" } },
          );
        }
        return new Response(
          JSON.stringify({ detail: "Analiz servisine şu anda ulaşılamıyor." }),
          { status: 503, headers: { "Content-Type": "application/json" } },
        );
      }
      return new Response(JSON.stringify([]), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      });
    });

    const user = userEvent.setup();
    renderPage();

    await user.type(screen.getByLabelText(/İlan Metni/i), "İlk ilan metni");
    await user.click(screen.getByRole("button", { name: "Analiz Et" }));
    expect(await screen.findByTestId("analysis-result-card")).toBeInTheDocument();

    await user.click(screen.getByRole("button", { name: "Analiz Et" }));
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Analiz servisine şu anda ulaşılamıyor.",
    );
    expect(screen.queryByTestId("analysis-result-card")).not.toBeInTheDocument();
  });
});
