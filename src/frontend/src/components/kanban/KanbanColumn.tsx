import { Box, Chip, Paper, Skeleton, Stack, Typography } from "@mui/material";
import { useDroppable } from "@dnd-kit/core";
import type { StatusColumnMeta } from "../../constants/applicationStatus";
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
        p: 1.75,
        borderRadius: 3,
        minHeight: 420,
        display: "flex",
        flexDirection: "column",
        bgcolor: isOver ? "rgba(79, 70, 229, 0.06)" : "#e2e8f080",
        border: "1.5px solid",
        borderColor: isOver ? "primary.main" : "#cbd5e199",
        borderStyle: isOver ? "dashed" : "solid",
        transition: "background-color 0.15s ease, border-color 0.15s ease",
      }}
    >
      <Stack
        direction="row"
        alignItems="center"
        justifyContent="space-between"
        sx={{ mb: 1.75, px: 0.5 }}
      >
        <Stack direction="row" alignItems="center" spacing={1}>
          <Box
            sx={{
              width: 10,
              height: 10,
              borderRadius: 0.75,
              bgcolor: meta.accentColor,
            }}
          />
          <Typography variant="subtitle1" fontWeight={700}>
            {meta.label}
          </Typography>
        </Stack>
        <Chip
          label={loading ? "…" : applications.length}
          size="small"
          sx={{
            height: 22,
            minWidth: 26,
            fontWeight: 700,
            fontSize: "0.75rem",
            bgcolor: meta.badgeBg,
            color: meta.badgeColor,
          }}
        />
      </Stack>

      <Stack spacing={1.5} sx={{ flexGrow: 1 }}>
        {loading ? (
          <>
            <Skeleton variant="rounded" height={122} sx={{ borderRadius: 2.5 }} />
            <Skeleton variant="rounded" height={122} sx={{ borderRadius: 2.5 }} />
          </>
        ) : applications.length === 0 ? (
          <Box
            sx={{
              p: 2.5,
              borderRadius: 2.5,
              border: "1px dashed",
              borderColor: "divider",
              bgcolor: "rgba(255, 255, 255, 0.65)",
              textAlign: "center",
            }}
          >
            <Typography variant="body2" fontWeight={600} color="text.secondary">
              Bu sütunda başvuru yok
            </Typography>
            <Typography variant="caption" color="text.disabled">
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
    </Paper>
  );
}
