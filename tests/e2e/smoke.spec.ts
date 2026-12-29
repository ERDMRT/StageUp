import { expect, test, type Locator, type Page } from "@playwright/test";

async function dragCardToColumn(page: Page, card: Locator, targetColumn: Locator) {
  // Bırakma animasyonunda kartın kopyası da ekranda olur; kopya kalkmadan tutamaca basma.
  await expect(page.getByRole("button", { name: /kartını sürükle/i })).toHaveCount(1);
  const handle = card.getByRole("button", { name: /kartını sürükle/i });
  await handle.scrollIntoViewIfNeeded();
  await targetColumn.scrollIntoViewIfNeeded();
  const handleBox = await handle.boundingBox();
  const columnBox = await targetColumn.boundingBox();

  if (!handleBox || !columnBox) {
    throw new Error("Sürükle-bırak için kart tutamacı veya hedef sütun konumu alınamadı.");
  }

  const startX = handleBox.x + handleBox.width / 2;
  const startY = handleBox.y + handleBox.height / 2;
  const endX = columnBox.x + columnBox.width / 2;
  const endY = columnBox.y + Math.min(180, columnBox.height / 2);
  const stepDir = Math.sign(endX - startX) || 1;

  await page.mouse.move(startX, startY);
  await page.mouse.down();
  // PointerSensor activationConstraint (distance: 6) eşiğini hedef yönünde güvenle aş.
  await page.mouse.move(startX + stepDir * 14, startY, { steps: 5 });
  await page.mouse.move(endX, endY, { steps: 16 });
  await page.waitForTimeout(100);
  await page.mouse.up();
}

test("ana kullanıcı akışı: kayıt, başvuru ekleme, sürükle-bırak, 422 hatası ve ilan analizi", async ({
  page,
}) => {
  const uniqueEmail = `e2e-${Date.now()}@ornek.com`;

  // 1. Kayıt ol → otomatik giriş ile Kanban panosu
  await page.goto("/register");
  await page.getByLabel(/Ad Soyad/i).fill("E2E Kullanıcısı");
  await page.getByLabel(/E-posta Adresi/i).fill(uniqueEmail);
  // Chromium, MUI'nin zorunlu yıldızını (aria-hidden) erişilebilir addan hariç tutar.
  await page.locator('input[name="password"]').fill("guclu-sifre-123");
  await page.locator('input[name="passwordConfirm"]').fill("guclu-sifre-123");
  await page.getByRole("button", { name: "Kayıt Ol" }).click();

  await expect(page.getByRole("heading", { name: "Kanban Panosu" })).toBeVisible();

  // 2. Yeni başvuru ekle
  await page.getByRole("button", { name: "Yeni Başvuru" }).click();
  await page.getByLabel(/Şirket/i).fill("Aselsan");
  await page.getByLabel(/Pozisyon/i).fill("Backend Stajyeri");
  await page.getByRole("button", { name: "Başvuruyu Kaydet" }).click();

  const appliedCol = page.getByTestId("kanban-column-applied");
  const interviewCol = page.getByTestId("kanban-column-interview");
  const rejectedCol = page.getByTestId("kanban-column-rejected");

  await expect(appliedCol.getByText("Aselsan")).toBeVisible();
  const card = appliedCol.locator('[data-testid^="application-card-"]').first();
  const cardTestId = await card.getAttribute("data-testid");
  if (!cardTestId) {
    throw new Error("Oluşturulan başvuru kartının data-testid değeri bulunamadı.");
  }

  // 3. Geçerli geçiş: Başvuruldu → Mülakat
  const toInterviewPromise = page.waitForResponse(
    (resp) => resp.url().includes("/status") && resp.request().method() === "PATCH",
  );
  await dragCardToColumn(page, page.getByTestId(cardTestId), interviewCol);
  expect((await toInterviewPromise).status()).toBe(200);
  await expect(interviewCol.getByTestId(cardTestId)).toBeVisible();

  // 4. Geçerli geçiş: Mülakat → Ret
  const toRejectedPromise = page.waitForResponse(
    (resp) => resp.url().includes("/status") && resp.request().method() === "PATCH",
  );
  await dragCardToColumn(page, page.getByTestId(cardTestId), rejectedCol);
  expect((await toRejectedPromise).status()).toBe(200);
  await expect(rejectedCol.getByTestId(cardTestId)).toBeVisible();

  // 5. Geçersiz geçiş: Ret → Mülakat (backend 422 dönmeli, kart Ret sütununda kalmalı)
  const invalidResponsePromise = page.waitForResponse(
    (resp) => resp.url().includes("/status") && resp.request().method() === "PATCH",
  );
  await dragCardToColumn(page, page.getByTestId(cardTestId), interviewCol);
  const invalidResponse = await invalidResponsePromise;
  expect(invalidResponse.status()).toBe(422);

  await expect(page.getByRole("alert")).toContainText("Ret → Mülakat geçişi yapılamaz");
  await expect(rejectedCol.getByTestId(cardTestId)).toBeVisible();

  // 6. İlan analizi (mock'lu backend)
  await page.locator("header").getByRole("link", { name: "İlan Analizi" }).click();
  await expect(page.getByRole("heading", { name: "İlan Analizi" })).toBeVisible();

  await page.getByLabel(/Yetenek Adı/i).fill("Python");
  await page.getByRole("button", { name: "Ekle" }).click();
  await expect(page.getByText("Python", { exact: true })).toBeVisible();

  await page
    .getByLabel(/İlan Metni/i)
    .fill(
      "Backend Geliştirici Stajyeri arıyoruz. Python ve SQL bilgisi zorunludur. Tercihen Docker.",
    );
  await page.getByLabel(/Başvuruya Bağla/i).click();
  await page.getByRole("option", { name: /Aselsan/i }).click();
  await page.getByRole("button", { name: "Analiz Et" }).click();

  const resultCard = page.getByTestId("analysis-result-card");
  await expect(resultCard).toBeVisible();
  await expect(resultCard.getByRole("progressbar")).toBeVisible();
  await expect(resultCard.getByTestId("matched-skills-list").getByText("Python")).toBeVisible();
  await expect(
    resultCard.getByTestId("missing-skills-list").getByText("SQL (Zorunlu)"),
  ).toBeVisible();
  await expect(
    resultCard.getByTestId("missing-skills-list").getByText("Docker (Tercih)"),
  ).toBeVisible();
});
