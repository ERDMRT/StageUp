import AddIcon from "@mui/icons-material/Add";
import InboxOutlinedIcon from "@mui/icons-material/InboxOutlined";
import RefreshIcon from "@mui/icons-material/Refresh";
import {
  Alert,
  Box,
  Button,
  Paper,
  Stack,
  Typography,
} from "@mui/material";
import {
  DndContext,
  DragOverlay,
  KeyboardSensor,
  PointerSensor,
  useSensor,
  useSensors,
  type DragEndEvent,
  type DragStartEvent,
} from "@dnd-kit/core";
import { useCallback, useEffect, useMemo, useState } from "react";
import {
  fetchApplications,
  updateApplicationStatus,
} from "../api/applications";
import { ApiError } from "../api/client";
import { ApplicationCard } from "../components/kanban/ApplicationCard";
import { KanbanColumn } from "../components/kanban/KanbanColumn";
import { QuickAddApplicationDialog } from "../components/kanban/QuickAddApplicationDialog";
import { KANBAN_COLUMNS } from "../constants/applicationStatus";
import type { Application, ApplicationStatus } from "../types/api";

const VALID_STATUSES = new Set<ApplicationStatus>(
  KANBAN_COLUMNS.map((col) => col.status),
);

export function KanbanPage() {
  const [applications, setApplications] = useState<Application[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [transitionError, setTransitionError] = useState<string | null>(null);
  const [activeId, setActiveId] = useState<number | null>(null);
  const [dialogOpen, setDialogOpen] = useState(false);

  const sensors = useSensors(
    useSensor(PointerSensor, { activationConstraint: { distance: 6 } }),
    useSensor(KeyboardSensor),
  );

  const loadBoard = useCallback(async () => {
    setLoading(true);
    setLoadError(null);
    try {
      const items = await fetchApplications();
      setApplications(items);
    } catch (err) {
      if (err instanceof ApiError) {
        setLoadError(err.message);
      } else {
        setLoadError("Başvurular yüklenirken bir hata oluştu.");
      }
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadBoard();
  }, [loadBoard]);

  const activeApplication = useMemo(
    () => applications.find((item) => item.id === activeId) ?? null,
    [applications, activeId],
  );

  const groupedByStatus = useMemo(() => {
    const map: Record<ApplicationStatus, Application[]> = {
      applied: [],
      interview: [],
      offer: [],
      rejected: [],
    };
    for (const application of applications) {
      map[application.status].push(application);
    }
    return map;
  }, [applications]);

  const handleMoveStatus = useCallback(
    async (applicationId: number, targetStatus: ApplicationStatus) => {
      const previous = applications;
      const targetItem = previous.find((item) => item.id === applicationId);
      if (!targetItem || targetItem.status === targetStatus) {
        return;
      }

      setTransitionError(null);
      // İyimser güncelleme: kart hemen yeni sütuna geçer, hata gelirse eski yerine döner.
      setApplications((current) =>
        current.map((item) =>
          item.id === applicationId ? { ...item, status: targetStatus } : item,
        ),
      );

      try {
        const updated = await updateApplicationStatus(applicationId, targetStatus);
        setApplications((current) =>
          current.map((item) => (item.id === updated.id ? updated : item)),
        );
      } catch (err) {
        // 422 veya diğer hatalarda kartı eski sütununa geri al.
        setApplications(previous);
        if (err instanceof ApiError) {
          setTransitionError(err.message);
        } else {
          setTransitionError("Durum güncellenemedi. Kart eski sütununa geri alındı.");
        }
      }
    },
    [applications],
  );

  function handleDragStart(event: DragStartEvent) {
    setActiveId(Number(event.active.id));
  }

  function handleDragEnd(event: DragEndEvent) {
    setActiveId(null);
    const { active, over } = event;
    if (!over) return;

    const targetStatus = String(over.id) as ApplicationStatus;
    if (!VALID_STATUSES.has(targetStatus)) return;

    void handleMoveStatus(Number(active.id), targetStatus);
  }

  function handleCreated(created: Application) {
    setApplications((current) => [created, ...current]);
  }

  return (
    <Stack spacing={3}>
      <Stack
        direction={{ xs: "column", sm: "row" }}
        justifyContent="space-between"
        alignItems={{ xs: "flex-start", sm: "center" }}
        spacing={2}
      >
        <Box>
          <Typography variant="h5">Kanban Panosu</Typography>
          <Typography variant="body2" color="text.secondary">
            Kartları sürükleyip bırakarak ya da kart menüsünden durumlarını
            güncelleyebilirsiniz.
          </Typography>
        </Box>
        <Button
          variant="contained"
          startIcon={<AddIcon />}
          onClick={() => setDialogOpen(true)}
        >
          Yeni Başvuru
        </Button>
      </Stack>

      {transitionError && (
        <Alert
          severity="error"
          role="alert"
          onClose={() => setTransitionError(null)}
        >
          {transitionError}
        </Alert>
      )}

      {loadError && (
        <Alert
          severity="error"
          role="alert"
          action={
            <Button
              color="inherit"
              size="small"
              startIcon={<RefreshIcon />}
              onClick={() => void loadBoard()}
            >
              Tekrar Dene
            </Button>
          }
        >
          {loadError}
        </Alert>
      )}

      {!loading && !loadError && applications.length === 0 && (
        <Paper
          elevation={0}
          sx={{
            p: 4,
            borderRadius: 3,
            border: "1px dashed",
            borderColor: "divider",
            textAlign: "center",
          }}
        >
          <Stack spacing={1.5} alignItems="center">
            <InboxOutlinedIcon sx={{ fontSize: 40, color: "text.disabled" }} />
            <Typography variant="h6">Henüz hiç başvurun yok</Typography>
            <Typography variant="body2" color="text.secondary" maxWidth={420}>
              İlk staj veya iş başvurunu ekleyerek aşamalarını takip etmeye ve
              ilan analizi yapmaya hemen başlayabilirsin.
            </Typography>
            <Button
              variant="contained"
              startIcon={<AddIcon />}
              onClick={() => setDialogOpen(true)}
            >
              İlk Başvurunu Ekle
            </Button>
          </Stack>
        </Paper>
      )}

      <DndContext
        sensors={sensors}
        onDragStart={handleDragStart}
        onDragEnd={handleDragEnd}
      >
        <Box
          sx={{
            display: "grid",
            gridTemplateColumns: {
              xs: "1fr",
              sm: "repeat(2, minmax(0, 1fr))",
              lg: "repeat(4, minmax(0, 1fr))",
            },
            gap: 2,
            alignItems: "start",
          }}
        >
          {KANBAN_COLUMNS.map((meta) => (
            <KanbanColumn
              key={meta.status}
              meta={meta}
              applications={groupedByStatus[meta.status]}
              loading={loading}
              onMoveStatus={(id, target) => void handleMoveStatus(id, target)}
            />
          ))}
        </Box>

        <DragOverlay>
          {activeApplication ? (
            <ApplicationCard application={activeApplication} isOverlay />
          ) : null}
        </DragOverlay>
      </DndContext>

      <QuickAddApplicationDialog
        open={dialogOpen}
        onClose={() => setDialogOpen(false)}
        onCreated={handleCreated}
      />
    </Stack>
  );
}
