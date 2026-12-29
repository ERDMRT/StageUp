/**
 * Tarayıcının yerel saat dilimine göre `YYYY-MM-DD` tarih dizesi üretir.
 * (`toISOString()` UTC tarihini döndürdüğü için gece 00:00–03:00 arası önceki günü verebilir.)
 */
export function formatLocalIsoDate(date: Date = new Date()): string {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
}

/** Sunucudan gelen anı `<input type="datetime-local">` biçimine (yerel saat) çevirir. */
export function toLocalDateTimeInput(iso: string): string {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return "";
  const hours = String(date.getHours()).padStart(2, "0");
  const minutes = String(date.getMinutes()).padStart(2, "0");
  return `${formatLocalIsoDate(date)}T${hours}:${minutes}`;
}

/** Örnek: `5 Ocak 2027 14:00` */
export function formatDateTime(iso: string): string {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return "";
  return new Intl.DateTimeFormat("tr-TR", {
    day: "numeric",
    month: "long",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  }).format(date);
}

/** Kalan süreyi 24 saatlik dilimlere göre değil, takvim gününe göre yazar. */
export function describeDaysLeft(iso: string, now: Date = new Date()): string {
  const target = new Date(iso);
  const dayNumber = (date: Date) =>
    Date.UTC(date.getFullYear(), date.getMonth(), date.getDate()) / 86_400_000;
  const days = dayNumber(target) - dayNumber(now);
  if (days <= 0) return "bugün";
  return days === 1 ? "yarın" : `${days} gün kaldı`;
}
