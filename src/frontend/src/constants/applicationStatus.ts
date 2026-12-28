import type { ApplicationStatus } from "../types/api";

export interface StatusColumnMeta {
  status: ApplicationStatus;
  label: string;
  accentColor: string;
  badgeBg: string;
  badgeColor: string;
  emptyHint: string;
  isTerminal?: boolean;
}

export const KANBAN_COLUMNS: StatusColumnMeta[] = [
  {
    status: "applied",
    label: "Başvuruldu",
    accentColor: "#3b82f6",
    badgeBg: "#dbeafe",
    badgeColor: "#1d4ed8",
    emptyHint: "Yeni başvuru ekleyerek başlayabilirsin.",
  },
  {
    status: "interview",
    label: "Mülakat",
    accentColor: "#f59e0b",
    badgeBg: "#fef3c7",
    badgeColor: "#b45309",
    emptyHint: "Mülakat aşamasına geçen kartları buraya sürükle.",
  },
  {
    status: "offer",
    label: "Teklif",
    accentColor: "#10b981",
    badgeBg: "#d1fae5",
    badgeColor: "#047857",
    emptyHint: "Teklif aldığın başvurular burada görünür.",
    isTerminal: true,
  },
  {
    status: "rejected",
    label: "Ret",
    accentColor: "#ef4444",
    badgeBg: "#fee2e2",
    badgeColor: "#b91c1c",
    emptyHint: "Olumsuz sonuçlanan başvurular burada listelenir.",
    isTerminal: true,
  },
];

export const STATUS_LABEL_MAP: Record<ApplicationStatus, string> = {
  applied: "Başvuruldu",
  interview: "Mülakat",
  offer: "Teklif",
  rejected: "Ret",
};
