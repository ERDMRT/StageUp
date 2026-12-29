import type {
  Application,
  ApplicationCreateInput,
  ApplicationUpdateInput,
} from "../types/api";
import { formatLocalIsoDate, toLocalDateTimeInput } from "./date";

export interface ApplicationFormValues {
  company: string;
  position: string;
  jobUrl: string;
  appliedAt: string;
  interviewAt: string;
  notes: string;
}

export type ApplicationFormErrors = Partial<Record<keyof ApplicationFormValues, string>>;

// Sınırlar backend ile aynıdır (src/backend/schemas/applications.py).
const MAX_NAME_LENGTH = 200;
const MAX_URL_LENGTH = 2048;
const MAX_NOTES_LENGTH = 10_000;

// Tarayıcı dört haneden uzun yıllara izin verir; backend kabul etmez.
const DATE_PATTERN = /^\d{4}-\d{2}-\d{2}$/;
const DATE_TIME_PATTERN = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2})?$/;

const INVALID_DATE_MESSAGE = "Geçerli bir tarih girin.";

export function emptyFormValues(now: Date = new Date()): ApplicationFormValues {
  return {
    company: "",
    position: "",
    jobUrl: "",
    appliedAt: formatLocalIsoDate(now),
    interviewAt: "",
    notes: "",
  };
}

export function formValuesFrom(application: Application): ApplicationFormValues {
  return {
    company: application.company,
    position: application.position,
    jobUrl: application.job_url ?? "",
    appliedAt: application.applied_at,
    interviewAt: application.interview_at ? toLocalDateTimeInput(application.interview_at) : "",
    notes: application.notes ?? "",
  };
}

function tooLong(value: string, limit: number): string | undefined {
  return value.length > limit
    ? `En fazla ${limit.toLocaleString("tr-TR")} karakter olabilir.`
    : undefined;
}

function isHttpUrl(value: string): boolean {
  if (/\s/.test(value)) return false;
  try {
    return ["http:", "https:"].includes(new URL(value).protocol);
  } catch {
    return false;
  }
}

function validateJobUrl(value: string): string | undefined {
  if (!value) return undefined;
  return (
    tooLong(value, MAX_URL_LENGTH) ??
    (isHttpUrl(value)
      ? undefined
      : "http:// veya https:// ile başlayan geçerli bir adres girin.")
  );
}

function isValidDate(value: string, pattern: RegExp): boolean {
  return pattern.test(value) && !Number.isNaN(new Date(value).getTime());
}

function validateAppliedAt(value: string): string | undefined {
  if (!value) return "Başvuru tarihi zorunludur.";
  return isValidDate(value, DATE_PATTERN) ? undefined : INVALID_DATE_MESSAGE;
}

/** Yalnızca hatalı alanları döndürür; boş nesne, formun gönderilebileceği anlamına gelir. */
export function validateApplicationForm(values: ApplicationFormValues): ApplicationFormErrors {
  const company = values.company.trim();
  const position = values.position.trim();
  const errors: ApplicationFormErrors = {
    company: company ? tooLong(company, MAX_NAME_LENGTH) : "Şirket zorunludur.",
    position: position ? tooLong(position, MAX_NAME_LENGTH) : "Pozisyon zorunludur.",
    jobUrl: validateJobUrl(values.jobUrl.trim()),
    appliedAt: validateAppliedAt(values.appliedAt),
    interviewAt:
      !values.interviewAt || isValidDate(values.interviewAt, DATE_TIME_PATTERN)
        ? undefined
        : INVALID_DATE_MESSAGE,
    notes: tooLong(values.notes.trim(), MAX_NOTES_LENGTH),
  };
  return Object.fromEntries(
    Object.entries(errors).filter(([, message]) => message !== undefined),
  );
}

export function toCreateInput(values: ApplicationFormValues): ApplicationCreateInput {
  return {
    company: values.company.trim(),
    position: values.position.trim(),
    job_url: values.jobUrl.trim() || null,
    applied_at: values.appliedAt,
    notes: values.notes.trim() || null,
  };
}

export function toUpdateInput(values: ApplicationFormValues): ApplicationUpdateInput {
  return {
    ...toCreateInput(values),
    // `datetime-local` saat dilimi taşımaz, yerel saat sayılır; backend dilimsiz saati kabul etmez.
    interview_at: values.interviewAt ? new Date(values.interviewAt).toISOString() : null,
  };
}
