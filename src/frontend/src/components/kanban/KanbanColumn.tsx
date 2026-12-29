import { Box, Chip, Paper, Skeleton, Stack, Typography } from "@mui/material";
import { useDroppable } from "@dnd-kit/core";
import type { StatusColumnMeta } from "../../constants/applicationStatus";
import { MONO_FONT_FAMILY } from "../../theme/theme";
import type { Application, ApplicationStatus } from "../../types/api";
import { ApplicationCard } from "./ApplicationCard";

interface KanbanColumnProps {
  meta: StatusColumnMeta;
  applications: Application[];
  loading: boolean;
  onMoveStatus: (applicationId: number, targetStatus: ApplicationStatus) => void;
}

export function KanbanColumn({
  meta,
  applications,
  loading,
  onMoveStatus,
}: KanbanColumnProps) {
  const { setNodeRef, isOver } = useDroppable({
    id: meta.status,
  });

  return (
    <Paper
      ref={setNodeRef}
      data-testid={`kanban-column-${meta.status}`}
      elevation={0}
      sx={{
        overflow: "hidden",
        borderRadius: 2.75,
        minHeight: 440,
        display: "flex",
        flexDirection: "column",
        bgcolor: isOver ? "rgba(13, 148, 136, 0.06)" : "#F3F2EC",
        border: "1.5px solid",
        borderColor: isOver ? "secondary.main" : "#E6E4DD",
        borderStyle: isOver ? "dashed" : "solid",
        transition: "background-color 150ms ease, border-color 150ms ease",
      }}
    >
      {/* Üst ince durum vurgu çizgisi */}
      <Box sx={{ height: 3, bgcolor: meta.accentColor, opacity: 0.9 }} />

      <Box sx={{ p: 1.5, display: "flex", flexDirection: "column", flexGrow: 1 }}>
        <Stack
          direction="row"
          alignItems="center"
          justifyContent="space-between"
          sx={{ mb: 1.5, px: 0.5 }}
        >
          <Stack direction="row" alignItems="center" spacing={0.9}>
            <Box
              sx={{
                width: 8,
                height: 8,
                borderRadius: "50%",
                bgcolor: meta.accentColor,
              }}
            />
            <Typography
              variant="subtitle2"
              fontWeight={700}
              sx={{ fontSize: "0.88rem" }}
            >
              {meta.label}
            </Typography>
          </Stack>
          <Chip
            label={loading ? "…" : applications.length}
            size="small"
            sx={{
              height: 22,
              minWidth: 26,
              fontFamily: MONO_FONT_FAMILY,
              fontWeight: 600,
              fontSize: "0.72rem",
              fontVariantNumeric: "tabular-nums",
              bgcolor: meta.badgeBg,
              color: meta.badgeColor,
              borderRadius: 1.5,
            }}
          />
        </Stack>

        <Stack spacing={1.25} sx={{ flexGrow: 1 }}>
          {loading ? (
            <>
              <Skeleton variant="rounded" height={126} sx={{ borderRadius: 2.25 }} />
              <Skeleton variant="rounded" height={126} sx={{ borderRadius: 2.25 }} />
            </>
          ) : applications.length === 0 ? (
            <Box
              sx={{
                px: 2,
                py: 3,
                borderRadius: 2.25,
                border: "1px dashed #D6D3C9",
                bgcolor: "rgba(255, 255, 255, 0.55)",
                textAlign: "center",
              }}
            >
              <Typography variant="body2" fontWeight={600} color="text.secondary" sx={{ fontSize: "0.82rem" }}>
                Bu sütunda başvuru yok
              </Typography>
              <Typography variant="caption" color="text.disabled" sx={{ display: "block", mt: 0.25 }}>
                {meta.emptyHint}
              </Typography>
            </Box>
          ) : (
            applications.map((application) => (
              <ApplicationCard
                key={application.id}
                application={application}
                onMoveStatus={onMoveStatus}
              />
            ))
          )}
        </Stack>
      </Box>
    </Paper>
  );
}
