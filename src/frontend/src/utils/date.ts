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
