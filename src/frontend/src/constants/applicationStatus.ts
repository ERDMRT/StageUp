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
    accentColor: "#2563EB",
    badgeBg: "#EFF6FF",
    badgeColor: "#1D4ED8",
    emptyHint: "Yeni bir başvuru ekleyerek süreci başlat.",
  },
  {
    status: "interview",
    label: "Mülakat",
    accentColor: "#D97706",
    badgeBg: "#FFFBEB",
    badgeColor: "#92400E",
    emptyHint: "Mülakat aşamasına geçen kartları buraya taşı.",
  },
  {
    status: "offer",
    label: "Teklif",
    accentColor: "#059669",
    badgeBg: "#ECFDF5",
    badgeColor: "#065F46",
    emptyHint: "Teklif aldığın başvurular burada toplanır.",
    isTerminal: true,
  },
  {
    status: "rejected",
    label: "Ret",
    accentColor: "#DC2626",
    badgeBg: "#FEF2F2",
    badgeColor: "#991B1B",
    emptyHint: "Olumsuz sonuçlanan kayıtlar burada arşivlenir.",
    isTerminal: true,
  },
];

export const STATUS_LABEL_MAP: Record<ApplicationStatus, string> = {
  applied: "Başvuruldu",
  interview: "Mülakat",
  offer: "Teklif",
  rejected: "Ret",
};
