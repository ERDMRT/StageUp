import AutoAwesomeOutlinedIcon from "@mui/icons-material/AutoAwesomeOutlined";
import CalendarTodayOutlinedIcon from "@mui/icons-material/CalendarTodayOutlined";
import DragIndicatorIcon from "@mui/icons-material/DragIndicator";
import EventAvailableOutlinedIcon from "@mui/icons-material/EventAvailableOutlined";
import MoreVertIcon from "@mui/icons-material/MoreVert";
import OpenInNewIcon from "@mui/icons-material/OpenInNew";
import {
  Box,
  Card,
  CardContent,
  Chip,
  Divider,
  IconButton,
  Link,
  Menu,
  MenuItem,
  Stack,
  Tooltip,
  Typography,
} from "@mui/material";
import { useDraggable } from "@dnd-kit/core";
import { CSS } from "@dnd-kit/utilities";
import { useState, type MouseEvent } from "react";
import { Link as RouterLink } from "react-router-dom";
import { KANBAN_COLUMNS } from "../../constants/applicationStatus";
import { MONO_FONT_FAMILY } from "../../theme/theme";
import type { Application, ApplicationStatus } from "../../types/api";

interface ApplicationCardProps {
  application: Application;
  onMoveStatus?: (applicationId: number, targetStatus: ApplicationStatus) => void;
  isOverlay?: boolean;
}

const AVATAR_TONES = [
  { bg: "#E0F2FE", fg: "#0369A1" },
  { bg: "#CCFBF1", fg: "#0F766E" },
  { bg: "#FEF3C7", fg: "#92400E" },
  { bg: "#FCE7F3", fg: "#9D174D" },
  { bg: "#ECFDF5", fg: "#065F46" },
  { bg: "#F1F5F9", fg: "#334155" },
];

function getCompanyMonogram(company: string): string {
  const words = company.trim().split(/\s+/).filter(Boolean);
  if (words.length >= 2) {
    return `${words[0][0]}${words[1][0]}`.toLocaleUpperCase("tr-TR");
  }
  return (words[0]?.slice(0, 2) || "??").toLocaleUpperCase("tr-TR");
}

function getAvatarTone(company: string) {
  let hash = 0;
  for (let i = 0; i < company.length; i += 1) {
    hash = (hash * 31 + company.charCodeAt(i)) >>> 0;
  }
  return AVATAR_TONES[hash % AVATAR_TONES.length];
}

function formatInterviewBadge(iso: string): string | null {
  const parsed = new Date(iso);
  if (Number.isNaN(parsed.getTime())) return null;
  return new Intl.DateTimeFormat("tr-TR", {
    day: "numeric",
    month: "short",
    hour: "2-digit",
    minute: "2-digit",
  }).format(parsed);
}

export function ApplicationCard({
  application,
  onMoveStatus,
  isOverlay = false,
}: ApplicationCardProps) {
  const [menuAnchor, setMenuAnchor] = useState<HTMLElement | null>(null);
  const { attributes, listeners, setNodeRef, transform, isDragging } = useDraggable({
    id: application.id,
    data: { application },
    disabled: isOverlay,
  });

  const style = transform
    ? { transform: CSS.Translate.toString(transform) }
    : undefined;

  const isTerminal =
    application.status === "offer" || application.status === "rejected";
  const tone = getAvatarTone(application.company);
  const interviewLabel = application.interview_at
    ? formatInterviewBadge(application.interview_at)
    : null;

  function handleMenuOpen(event: MouseEvent<HTMLButtonElement>) {
    event.stopPropagation();
    setMenuAnchor(event.currentTarget);
  }

  function handleMenuClose() {
    setMenuAnchor(null);
  }

  function handleSelectStatus(target: ApplicationStatus) {
    handleMenuClose();
    if (target !== application.status && onMoveStatus) {
      onMoveStatus(application.id, target);
    }
  }

  return (
    <Card
      ref={isOverlay ? undefined : setNodeRef}
      style={style}
      data-testid={isOverlay ? undefined : `application-card-${application.id}`}
      elevation={0}
      sx={{
        borderRadius: 2.25,
        border: "1px solid",
        borderColor: isDragging || isOverlay ? "secondary.main" : "divider",
        bgcolor: "background.paper",
        opacity: isDragging ? 0.4 : 1,
        boxShadow: isOverlay
          ? "0 18px 34px rgba(17, 24, 28, 0.16)"
          : "0 1px 2px rgba(17, 24, 28, 0.03)",
        transition:
          "border-color 150ms ease, box-shadow 150ms ease, transform 150ms ease",
        "&:hover": isOverlay
          ? {}
          : {
              borderColor: "#CFCBC1",
              boxShadow: "0 6px 16px rgba(17, 24, 28, 0.07)",
              transform: "translateY(-2px)",
            },
      }}
    >
      <CardContent sx={{ p: 1.75, "&:last-child": { pb: 1.4 } }}>
        <Stack spacing={1.2}>
          <Stack direction="row" spacing={1.1} alignItems="flex-start">
            <Box
              sx={{
                width: 30,
                height: 30,
                borderRadius: 1.5,
                bgcolor: tone.bg,
                color: tone.fg,
                display: "grid",
                placeItems: "center",
                fontFamily: MONO_FONT_FAMILY,
                fontSize: "0.7rem",
                fontWeight: 600,
                flexShrink: 0,
                mt: 0.15,
              }}
              aria-hidden="true"
            >
              {getCompanyMonogram(application.company)}
            </Box>

            <Box sx={{ minWidth: 0, flexGrow: 1 }}>
              <Typography
                variant="subtitle2"
                fontWeight={700}
                noWrap
                title={application.company}
                sx={{ lineHeight: 1.25 }}
              >
                {application.company}
              </Typography>
              <Typography
                variant="body2"
                color="text.secondary"
                noWrap
                title={application.position}
                sx={{ fontSize: "0.8rem", lineHeight: 1.35 }}
              >
                {application.position}
              </Typography>
            </Box>

            <Stack direction="row" spacing={0.1} alignItems="center" sx={{ mr: -0.5 }}>
              {!isOverlay && onMoveStatus && (
                <Tooltip title="Durumu taşı">
                  <IconButton
                    size="small"
                    aria-label={`${application.company} durumunu değiştir`}
                    onClick={handleMenuOpen}
                    sx={{ p: 0.4, color: "text.secondary" }}
                  >
                    <MoreVertIcon sx={{ fontSize: 17 }} />
                  </IconButton>
                </Tooltip>
              )}
              <Box
                component="button"
                type="button"
                aria-label={`${application.company} kartını sürükle`}
                {...(isOverlay ? {} : attributes)}
                {...(isOverlay ? {} : listeners)}
                sx={{
                  border: 0,
                  bgcolor: "transparent",
                  p: 0.4,
                  borderRadius: 1,
                  display: "grid",
                  placeItems: "center",
                  color: "text.disabled",
                  cursor: isOverlay ? "grabbing" : "grab",
                  touchAction: "none",
                  transition: "color 120ms ease, background-color 120ms ease",
                  "&:hover": {
                    color: "text.primary",
                    bgcolor: "rgba(17, 24, 28, 0.06)",
                  },
                }}
              >
                <DragIndicatorIcon sx={{ fontSize: 17 }} />
              </Box>
            </Stack>
          </Stack>

          {application.notes && (
            <Typography
              variant="caption"
              color="text.secondary"
              sx={{
                display: "-webkit-box",
                WebkitLineClamp: 2,
                WebkitBoxOrient: "vertical",
                overflow: "hidden",
                lineHeight: 1.45,
                fontSize: "0.76rem",
              }}
            >
              {application.notes}
            </Typography>
          )}

          <Stack
            direction="row"
            alignItems="center"
            spacing={0.75}
            flexWrap="wrap"
            useFlexGap
          >
            <Box
              sx={{
                display: "inline-flex",
                alignItems: "center",
                gap: 0.5,
                px: 0.75,
                py: 0.2,
                borderRadius: 1,
                bgcolor: "#F5F4F0",
                color: "text.secondary",
                fontFamily: MONO_FONT_FAMILY,
                fontSize: "0.69rem",
                fontWeight: 500,
              }}
            >
              <CalendarTodayOutlinedIcon sx={{ fontSize: 11, opacity: 0.7 }} />
              {application.applied_at}
            </Box>

            {interviewLabel && !isTerminal && (
              <Box
                sx={{
                  display: "inline-flex",
                  alignItems: "center",
                  gap: 0.45,
                  px: 0.75,
                  py: 0.2,
                  borderRadius: 1,
                  bgcolor: "#FFFBEB",
                  color: "#92400E",
                  border: "1px solid #FDE68A",
                  fontSize: "0.69rem",
                  fontWeight: 600,
                }}
              >
                <EventAvailableOutlinedIcon sx={{ fontSize: 12 }} />
                {interviewLabel}
              </Box>
            )}

            {isTerminal && (
              <Chip
                label="Son durum"
                size="small"
                sx={{
                  height: 19,
                  fontSize: "0.66rem",
                  fontWeight: 700,
                  bgcolor:
                    application.status === "offer" ? "#ECFDF5" : "#FEF2F2",
                  color:
                    application.status === "offer" ? "#065F46" : "#991B1B",
                  border: "1px solid",
                  borderColor:
                    application.status === "offer" ? "#A7F3D0" : "#FECACA",
                }}
              />
            )}

            {application.job_url && (
              <Tooltip title="İlan linkini aç">
                <Link
                  href={application.job_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  aria-label="İlan linkini yeni sekmede aç"
                  sx={{
                    ml: "auto !important",
                    display: "inline-flex",
                    alignItems: "center",
                    color: "text.secondary",
                    "&:hover": { color: "secondary.dark" },
                  }}
                >
                  <OpenInNewIcon sx={{ fontSize: 14 }} />
                </Link>
              </Tooltip>
            )}
          </Stack>

          <Divider sx={{ borderColor: "#F0EEE7" }} />

          <Stack
            direction="row"
            justifyContent="space-between"
            alignItems="center"
          >
            <Link
              component={RouterLink}
              to={`/applications/${application.id}`}
              variant="caption"
              fontWeight={600}
              underline="hover"
              sx={{ color: "text.secondary", "&:hover": { color: "text.primary" } }}
            >
              Detay
            </Link>
            <Link
              component={RouterLink}
              to={`/analyses?applicationId=${application.id}`}
              variant="caption"
              fontWeight={600}
              underline="hover"
              sx={{
                display: "inline-flex",
                alignItems: "center",
                gap: 0.4,
                color: "secondary.dark",
              }}
            >
              <AutoAwesomeOutlinedIcon sx={{ fontSize: 13 }} />
              İlan Analizi
            </Link>
          </Stack>
        </Stack>
      </CardContent>

      <Menu
        anchorEl={menuAnchor}
        open={Boolean(menuAnchor)}
        onClose={handleMenuClose}
      >
        {KANBAN_COLUMNS.filter((col) => col.status !== application.status).map(
          (col) => (
            <MenuItem
              key={col.status}
              onClick={() => handleSelectStatus(col.status)}
              sx={{ fontSize: "0.85rem", gap: 1 }}
            >
              <Box
                sx={{
                  width: 7,
                  height: 7,
                  borderRadius: "50%",
                  bgcolor: col.accentColor,
                }}
              />
              {col.label} sütununa taşı
            </MenuItem>
          ),
        )}
      </Menu>
    </Card>
  );
}
