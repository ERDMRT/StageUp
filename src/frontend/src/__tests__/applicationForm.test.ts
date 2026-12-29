import { describe, expect, it } from "vitest";
import type { Application } from "../types/api";
import {
  emptyFormValues,
  formValuesFrom,
  toCreateInput,
  toUpdateInput,
  validateApplicationForm,
  type ApplicationFormValues,
} from "../utils/applicationForm";
import { describeDaysLeft, toLocalDateTimeInput } from "../utils/date";

const VALID: ApplicationFormValues = {
  company: "Aselsan",
  position: "Backend Stajyeri",
  jobUrl: "https://ornek.com/ilan/1",
  appliedAt: "2026-12-20",
  interviewAt: "2027-01-05T14:00",
  notes: "",
};

const APPLICATION: Application = {
  id: 7,
  company: "Aselsan",
  position: "Backend Stajyeri",
  job_url: null,
  applied_at: "2026-12-20",
  notes: null,
  status: "applied",
  interview_at: null,
  created_at: "2026-12-20T10:00:00Z",
  updated_at: "2026-12-20T10:00:00Z",
};

describe("validateApplicationForm", () => {
  it("geçerli formda hata döndürmez", () => {
    expect(validateApplicationForm(VALID)).toEqual({});
  });

  it("opsiyonel alanlar boşken hata döndürmez", () => {
    expect(
      validateApplicationForm({ ...VALID, jobUrl: " ", interviewAt: "", notes: "" }),
    ).toEqual({});
  });

  it.each([
    ["company", "   ", "Şirket zorunludur."],
    ["company", "x".repeat(201), "En fazla 200 karakter olabilir."],
    ["position", "", "Pozisyon zorunludur."],
    ["position", "x".repeat(201), "En fazla 200 karakter olabilir."],
    ["appliedAt", "", "Başvuru tarihi zorunludur."],
    ["appliedAt", "12026-12-20", "Geçerli bir tarih girin."],
    ["interviewAt", "12027-01-05T14:00", "Geçerli bir tarih girin."],
    ["jobUrl", "javascript:alert(1)", "http:// veya https:// ile başlayan geçerli bir adres girin."],
    ["jobUrl", "ornek.com/ilan", "http:// veya https:// ile başlayan geçerli bir adres girin."],
    ["jobUrl", "https://ornek.com/ilan 1", "http:// veya https:// ile başlayan geçerli bir adres girin."],
    ["jobUrl", `https://ornek.com/${"x".repeat(2048)}`, "En fazla 2.048 karakter olabilir."],
    ["notes", "x".repeat(10_001), "En fazla 10.000 karakter olabilir."],
  ] as const)("%s alanındaki hatalı değeri yakalar (%#)", (field, value, message) => {
    expect(validateApplicationForm({ ...VALID, [field]: value })).toEqual({ [field]: message });
  });
});

describe("form değerleri ile API gövdesi arasındaki dönüşüm", () => {
  it("boş opsiyonel alanları null gönderir ve boşlukları kırpar", () => {
    const values = { ...VALID, company: " Aselsan ", jobUrl: " ", interviewAt: "", notes: " " };

    expect(toUpdateInput(values)).toEqual({
      company: "Aselsan",
      position: "Backend Stajyeri",
      job_url: null,
      applied_at: "2026-12-20",
      interview_at: null,
      notes: null,
    });
  });

  it("mülakat saatini kullanıcının yerel saatinden UTC'ye çevirir", () => {
    expect(toUpdateInput(VALID).interview_at).toBe(new Date(2027, 0, 5, 14, 0).toISOString());
  });

  it("yeni başvuruda mülakat tarihi göndermez", () => {
    expect(toCreateInput(VALID)).not.toHaveProperty("interview_at");
  });

  it("kayıtlı başvuruyu forma doldurur", () => {
    const interviewAt = new Date(2027, 0, 5, 9, 5).toISOString();

    expect(formValuesFrom({ ...APPLICATION, interview_at: interviewAt })).toEqual({
      company: "Aselsan",
      position: "Backend Stajyeri",
      jobUrl: "",
      appliedAt: "2026-12-20",
      interviewAt: "2027-01-05T09:05",
      notes: "",
    });
  });

  it("boş formda başvuru tarihi bugündür", () => {
    expect(emptyFormValues(new Date(2026, 11, 29, 0, 30)).appliedAt).toBe("2026-12-29");
  });
});

describe("tarih yardımcıları", () => {
  it("bozuk tarihte boş değer döndürür", () => {
    expect(toLocalDateTimeInput("bozuk")).toBe("");
  });

  it.each([
    [new Date(2026, 11, 29, 23, 0), "bugün"],
    [new Date(2026, 11, 30, 0, 10), "yarın"],
    [new Date(2027, 0, 5, 14, 0), "7 gün kaldı"],
  ])("kalan günü takvim gününe göre yazar (%#)", (interview, expected) => {
    const now = new Date(2026, 11, 29, 22, 0);
    expect(describeDaysLeft(interview.toISOString(), now)).toBe(expected);
  });
});
