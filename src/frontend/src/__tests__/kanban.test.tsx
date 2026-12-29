import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { ThemeProvider } from "@mui/material";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { KanbanPage } from "../pages/KanbanPage";
import { theme } from "../theme/theme";
import type { Application } from "../types/api";
import { formatLocalIsoDate } from "../utils/date";

const SAMPLE_APPS: Application[] = [
  {
    id: 1,
    company: "Trendyol",
    position: "Frontend Stajyeri",
    job_url: "https://example.com/1",
    applied_at: "2026-12-20",
    notes: "React ve TypeScript isteniyor",
    status: "applied",
    created_at: "2026-12-20T10:00:00Z",
    updated_at: "2026-12-20T10:00:00Z",
  },
  {
    id: 2,
    company: "Ornek Tech",
    position: "Backend Stajyeri",
    job_url: null,
    applied_at: "2026-12-10",
    notes: null,
    status: "rejected",
    created_at: "2026-12-10T10:00:00Z",
    updated_at: "2026-12-15T10:00:00Z",
  },
];

function renderKanban() {
  return render(
    <ThemeProvider theme={theme}>
      <MemoryRouter>
        <KanbanPage />
      </MemoryRouter>
    </ThemeProvider>,
  );
}

describe("KanbanPage", () => {
  it("dört sütunu ve başvuruları doğru sütunlarda gösterir", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(JSON.stringify(SAMPLE_APPS), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      }),
    );

    renderKanban();

    const appliedCol = await screen.findByTestId("kanban-column-applied");
    const interviewCol = screen.getByTestId("kanban-column-interview");
    const offerCol = screen.getByTestId("kanban-column-offer");
    const rejectedCol = screen.getByTestId("kanban-column-rejected");

    expect(await within(appliedCol).findByText("Trendyol")).toBeInTheDocument();
    expect(within(rejectedCol).getByText("Ornek Tech")).toBeInTheDocument();
    expect(within(interviewCol).getByText("Bu sütunda başvuru yok")).toBeInTheDocument();
    expect(within(offerCol).getByText("Bu sütunda başvuru yok")).toBeInTheDocument();
  });

  it("başvuru yokken boş durum kartını gösterir", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(JSON.stringify([]), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      }),
    );

    renderKanban();
    expect(await screen.findByText("Henüz hiç başvurun yok")).toBeInTheDocument();
  });

  it("geçerli durum geçişinde PATCH /status çağırır ve kartı taşır", async () => {
    const fetchSpy = vi
      .spyOn(globalThis, "fetch")
      .mockImplementation(async (input, init) => {
        const url = String(input);
        if (url.endsWith("/api/applications/1/status") && init?.method === "PATCH") {
          return new Response(
            JSON.stringify({ ...SAMPLE_APPS[0], status: "interview" }),
            { status: 200, headers: { "Content-Type": "application/json" } },
          );
        }
        return new Response(JSON.stringify(SAMPLE_APPS), {
          status: 200,
          headers: { "Content-Type": "application/json" },
        });
      });

    const user = userEvent.setup();
    renderKanban();

    await screen.findByText("Trendyol");
    await user.click(screen.getByRole("button", { name: "Trendyol durumunu değiştir" }));
    await user.click(await screen.findByRole("menuitem", { name: "Mülakat sütununa taşı" }));

    const interviewCol = screen.getByTestId("kanban-column-interview");
    expect(await within(interviewCol).findByText("Trendyol")).toBeInTheDocument();
    expect(fetchSpy).toHaveBeenCalledWith(
      "/api/applications/1/status",
      expect.objectContaining({
        method: "PATCH",
        body: JSON.stringify({ status: "interview" }),
      }),
    );
  });

  it("422 hatasında kartı eski sütununa geri alır ve uyarı gösterir", async () => {
    vi.spyOn(globalThis, "fetch").mockImplementation(async (input, init) => {
      const url = String(input);
      if (url.endsWith("/api/applications/2/status") && init?.method === "PATCH") {
        return new Response(
          JSON.stringify({
            detail: "Ret → Mülakat geçişi yapılamaz. Ret son durumdur, değiştirilemez.",
          }),
          { status: 422, headers: { "Content-Type": "application/json" } },
        );
      }
      return new Response(JSON.stringify(SAMPLE_APPS), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      });
    });

    const user = userEvent.setup();
    renderKanban();

    await screen.findByText("Ornek Tech");
    await user.click(
      screen.getByRole("button", { name: "Ornek Tech durumunu değiştir" }),
    );
    await user.click(
      await screen.findByRole("menuitem", { name: "Mülakat sütununa taşı" }),
    );

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Ret → Mülakat geçişi yapılamaz. Ret son durumdur, değiştirilemez.",
    );

    const rejectedCol = screen.getByTestId("kanban-column-rejected");
    const interviewCol = screen.getByTestId("kanban-column-interview");
    await waitFor(() => {
      expect(within(rejectedCol).getByText("Ornek Tech")).toBeInTheDocument();
      expect(within(interviewCol).queryByText("Ornek Tech")).not.toBeInTheDocument();
    });
  });

  it("yeni başvuru ekleme modalı POST /api/applications çağırır", async () => {
    const fetchSpy = vi
      .spyOn(globalThis, "fetch")
      .mockImplementation(async (input, init) => {
        const url = String(input);
        if (url.endsWith("/api/applications") && init?.method === "POST") {
          const payload = JSON.parse(String(init.body));
          return new Response(
            JSON.stringify({
              id: 3,
              ...payload,
              status: "applied",
              created_at: "2026-12-28T10:00:00Z",
              updated_at: "2026-12-28T10:00:00Z",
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
    renderKanban();

    await screen.findByText("Henüz hiç başvurun yok");
    await user.click(screen.getByRole("button", { name: "Yeni Başvuru" }));
    await user.type(screen.getByLabelText(/Şirket/i), "Aselsan");
    await user.type(screen.getByLabelText(/Pozisyon/i), "Yazılım Stajyeri");
    await user.click(screen.getByRole("button", { name: "Başvuruyu Kaydet" }));

    const appliedCol = screen.getByTestId("kanban-column-applied");
    expect(await within(appliedCol).findByText("Aselsan")).toBeInTheDocument();
    expect(fetchSpy).toHaveBeenCalledWith(
      "/api/applications",
      expect.objectContaining({ method: "POST" }),
    );
  });

  it("eşzamanlı taşımada bir kart 422 alırsa yalnızca o kart geri alınır", async () => {
    let rejectCard2!: (response: Response) => void;
    const card2Promise = new Promise<Response>((resolve) => {
      rejectCard2 = resolve;
    });

    vi.spyOn(globalThis, "fetch").mockImplementation(async (input, init) => {
      const url = String(input);
      if (url.endsWith("/api/applications/2/status") && init?.method === "PATCH") {
        return card2Promise;
      }
      if (url.endsWith("/api/applications/1/status") && init?.method === "PATCH") {
        return new Response(
          JSON.stringify({ ...SAMPLE_APPS[0], status: "interview" }),
          { status: 200, headers: { "Content-Type": "application/json" } },
        );
      }
      return new Response(JSON.stringify(SAMPLE_APPS), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      });
    });

    const user = userEvent.setup();
    renderKanban();

    await screen.findByText("Ornek Tech");
    // 1. Önce Kart 2 (rejected -> interview) isteğini başlat; yanıt beklesin.
    await user.click(
      screen.getByRole("button", { name: "Ornek Tech durumunu değiştir" }),
    );
    await user.click(
      await screen.findByRole("menuitem", { name: "Mülakat sütununa taşı" }),
    );

    // 2. Kart 2 hâlâ uçuşta iken Kart 1'i (applied -> interview) başarıyla taşı.
    await user.click(
      screen.getByRole("button", { name: "Trendyol durumunu değiştir" }),
    );
    await user.click(
      await screen.findByRole("menuitem", { name: "Mülakat sütununa taşı" }),
    );

    const interviewCol = screen.getByTestId("kanban-column-interview");
    const rejectedCol = screen.getByTestId("kanban-column-rejected");
    expect(await within(interviewCol).findByText("Trendyol")).toBeInTheDocument();

    // 3. Şimdi Kart 2 için 422 yanıtı gelsin: yalnızca Kart 2 geri dönmeli, Kart 1 Mülakat'ta kalmalı!
    rejectCard2(
      new Response(
        JSON.stringify({
          detail: "Ret → Mülakat geçişi yapılamaz. Ret son durumdur, değiştirilemez.",
        }),
        { status: 422, headers: { "Content-Type": "application/json" } },
      ),
    );

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Ret → Mülakat geçişi yapılamaz. Ret son durumdur, değiştirilemez.",
    );
    await waitFor(() => {
      expect(within(rejectedCol).getByText("Ornek Tech")).toBeInTheDocument();
      expect(within(interviewCol).getByText("Trendyol")).toBeInTheDocument();
    });
  });

  it("formatLocalIsoDate gece yarısı sonrasında yerel tarihi döndürür", () => {
    const afterMidnight = new Date(2026, 11, 29, 0, 30, 0);
    expect(formatLocalIsoDate(afterMidnight)).toBe("2026-12-29");
  });

  it("klavye sensörü ile sürükle-bırak yaparak PATCH /status çağırır", async () => {
    const fetchSpy = vi
      .spyOn(globalThis, "fetch")
      .mockImplementation(async (input, init) => {
        const url = String(input);
        if (url.endsWith("/api/applications/1/status") && init?.method === "PATCH") {
          return new Response(
            JSON.stringify({ ...SAMPLE_APPS[0], status: "interview" }),
            { status: 200, headers: { "Content-Type": "application/json" } },
          );
        }
        return new Response(JSON.stringify(SAMPLE_APPS), {
          status: 200,
          headers: { "Content-Type": "application/json" },
        });
      });

    const originalRect = Element.prototype.getBoundingClientRect;
    Element.prototype.getBoundingClientRect = function () {
      const testId = this.getAttribute?.("data-testid");
      const makeRect = (left: number, top: number, width: number, height: number): DOMRect =>
        ({
          left,
          top,
          right: left + width,
          bottom: top + height,
          width,
          height,
          x: left,
          y: top,
          toJSON: () => ({}),
        }) as DOMRect;
      const rect = (() => {
        if (testId === "kanban-column-applied") return makeRect(0, 0, 100, 300);
        if (testId === "kanban-column-interview") return makeRect(100, 0, 100, 300);
        if (testId === "kanban-column-offer") return makeRect(200, 0, 100, 300);
        if (testId === "kanban-column-rejected") return makeRect(300, 0, 100, 300);
        if (testId === "application-card-1") return makeRect(10, 40, 80, 80);
        if (this.getAttribute?.("aria-label") === "Trendyol kartını sürükle") {
          return makeRect(80, 50, 16, 16);
        }
        return makeRect(10, 40, 80, 80);
      })();
      const transform = (this as HTMLElement).style?.transform || "";
      const match = transform.match(/translate3d\(([-\d.]+)px,\s*([-\d.]+)px/);
      if (match) {
        const dx = Number(match[1]);
        const dy = Number(match[2]);
        return makeRect(rect.left + dx, rect.top + dy, rect.width, rect.height);
      }
      return rect;
    };

    try {
      const user = userEvent.setup();
      renderKanban();
      await screen.findByText("Trendyol");
      const handle = screen.getByRole("button", { name: "Trendyol kartını sürükle" });
      handle.focus();
      await user.keyboard(" ");
      await user.keyboard("{ArrowRight}{ArrowRight}{ArrowRight}");
      await user.keyboard(" ");

      await waitFor(() => {
        expect(fetchSpy).toHaveBeenCalledWith(
          "/api/applications/1/status",
          expect.objectContaining({
            method: "PATCH",
            body: JSON.stringify({ status: "interview" }),
          }),
        );
      });
    } finally {
      Element.prototype.getBoundingClientRect = originalRect;
    }
  });
});
