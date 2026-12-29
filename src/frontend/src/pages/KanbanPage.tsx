import AddIcon from "@mui/icons-material/Add";
import InboxOutlinedIcon from "@mui/icons-material/InboxOutlined";
import RefreshIcon from "@mui/icons-material/Refresh";
import SearchIcon from "@mui/icons-material/Search";
import {
  Alert,
  Box,
  Button,
  InputAdornment,
  Paper,
  Stack,
  TextField,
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
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  fetchApplications,
  updateApplicationStatus,
} from "../api/applications";
import { ApiError } from "../api/client";
import { UpcomingInterviews } from "../components/applications/UpcomingInterviews";
import { ApplicationCard } from "../components/kanban/ApplicationCard";
import { KanbanColumn } from "../components/kanban/KanbanColumn";
import { QuickAddApplicationDialog } from "../components/kanban/QuickAddApplicationDialog";
import { KANBAN_COLUMNS } from "../constants/applicationStatus";
import { MONO_FONT_FAMILY } from "../theme/theme";
import type { Application, ApplicationStatus } from "../types/api";

const VALID_STATUSES = new Set<ApplicationStatus>(
  KANBAN_COLUMNS.map((col) => col.status),
);

export function KanbanPage() {
  const [applications, setApplications] = useState<Application[]>([]);
  const applicationsRef = useRef<Application[]>([]);
  applicationsRef.current = applications;
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [transitionError, setTransitionError] = useState<string | null>(null);
  const [searchQuery, setSearchQuery] = useState("");
  const [activeId, setActiveId] = useState<number | null>(null);
  const [dialogOpen, setDialogOpen] = useState(false);
  const [interviewsVersion, setInterviewsVersion] = useState(0);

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

  const filteredApplications = useMemo(() => {
    const q = searchQuery.trim().toLocaleLowerCase("tr-TR");
    if (!q) return applications;
    return applications.filter(
      (item) =>
        item.company.toLocaleLowerCase("tr-TR").includes(q) ||
        item.position.toLocaleLowerCase("tr-TR").includes(q),
    );
  }, [applications, searchQuery]);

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
    for (const application of filteredApplications) {
      map[application.status].push(application);
    }
    return map;
  }, [filteredApplications]);

  const summaryMetrics = useMemo(() => {
    const total = applications.length;
    const active = applications.filter(
      (item) => item.status === "applied" || item.status === "interview",
    ).length;
    const reachedInterview = applications.filter(
      (item) => item.status === "interview" || item.status === "offer",
    ).length;
    const offers = applications.filter((item) => item.status === "offer").length;
    const interviewRate = total > 0 ? Math.round((reachedInterview / total) * 100) : 0;
    return { total, active, interviewRate, offers };
  }, [applications]);

  const handleMoveStatus = useCallback(
    async (applicationId: number, targetStatus: ApplicationStatus) => {
      const targetItem = applicationsRef.current.find(
        (item) => item.id === applicationId,
      );
      if (!targetItem || targetItem.status === targetStatus) {
        return;
      }

      const previousStatus = targetItem.status;
      setTransitionError(null);
      // İyimser güncelleme: kart hemen yeni sütuna geçer, hata gelirse yalnızca bu kart eski yerine döner.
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
        setInterviewsVersion((version) => version + 1);
      } catch (err) {
        // 422 veya diğer hatalarda eşzamanlı taşınan diğer kartları bozmadan yalnızca hatalı kartı geri al.
        setApplications((current) =>
          current.map((item) =>
            item.id === applicationId ? { ...item, status: previousStatus } : item,
          ),
        );
        if (err instanceof ApiError) {
          setTransitionError(err.message);
        } else {
          setTransitionError("Durum güncellenemedi. Kart eski sütununa geri alındı.");
        }
      }
    },
    [],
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
    <Stack spacing={2.75}>
      <Stack
        direction={{ xs: "column", md: "row" }}
        justifyContent="space-between"
        alignItems={{ xs: "flex-start", md: "flex-end" }}
        spacing={2}
      >
        <Box>
          <Typography variant="h5" sx={{ fontSize: "1.6rem" }}>
            Kanban Panosu
          </Typography>
          <Typography variant="body2" color="text.secondary" sx={{ mt: 0.35 }}>
            Kartları sürükleyip bırakarak ya da kart menüsünden aşamalarını güncelleyebilirsin.
          </Typography>
        </Box>

        <Stack
          direction={{ xs: "column", sm: "row" }}
          spacing={1.25}
          sx={{ width: { xs: "100%", md: "auto" } }}
        >
          {applications.length > 0 && (
            <TextField
              size="small"
              placeholder="Şirket veya pozisyon ara..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              aria-label="Şirket veya pozisyon ara"
              sx={{ minWidth: { sm: 240 } }}
              InputProps={{
                startAdornment: (
                  <InputAdornment position="start">
                    <SearchIcon sx={{ fontSize: 18, color: "text.disabled" }} />
                  </InputAdornment>
                ),
              }}
            />
          )}
          <Button
            variant="contained"
            startIcon={<AddIcon />}
            onClick={() => setDialogOpen(true)}
            sx={{ whiteSpace: "nowrap", px: 2 }}
          >
            Yeni Başvuru
          </Button>
        </Stack>
      </Stack>

      {!loading && !loadError && applications.length > 0 && (
        <Box
          sx={{
            display: "grid",
            gridTemplateColumns: {
              xs: "repeat(2, minmax(0, 1fr))",
              md: "repeat(4, minmax(0, 1fr))",
            },
            bgcolor: "#FFFFFF",
            borderRadius: 2.5,
            border: "1px solid",
            borderColor: "divider",
            overflow: "hidden",
          }}
        >
          {[
            { label: "Toplam Başvuru", value: summaryMetrics.total, accent: "#11181C" },
            { label: "Aktif Süreç", value: summaryMetrics.active, accent: "#2563EB" },
            {
              label: "Mülakat Oranı",
              value: `%${summaryMetrics.interviewRate}`,
              accent: "#D97706",
            },
            { label: "Teklif", value: summaryMetrics.offers, accent: "#059669" },
          ].map((metric, idx) => (
            <Box
              key={metric.label}
              sx={{
                px: 2.25,
                py: 1.5,
                borderRight: {
                  xs: idx % 2 === 0 ? "1px solid" : "none",
                  md: idx < 3 ? "1px solid" : "none",
                },
                borderBottom: {
                  xs: idx < 2 ? "1px solid" : "none",
                  md: "none",
                },
                borderColor: "divider",
              }}
            >
              <Typography variant="caption" color="text.secondary" fontWeight={600}>
                {metric.label}
              </Typography>
              <Typography
                sx={{
                  fontFamily: MONO_FONT_FAMILY,
                  fontSize: "1.35rem",
                  fontWeight: 600,
                  fontVariantNumeric: "tabular-nums",
                  color: metric.accent,
                  lineHeight: 1.25,
                  mt: 0.25,
                }}
              >
                {metric.value}
              </Typography>
            </Box>
          ))}
        </Box>
      )}

      {!loading && !loadError && applications.length > 0 && (
        <UpcomingInterviews refreshKey={interviewsVersion} />
      )}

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
            p: 4.5,
            borderRadius: 3,
            border: "1px dashed #D6D3C9",
            bgcolor: "#FFFFFF",
            textAlign: "center",
          }}
        >
          <Stack spacing={1.5} alignItems="center">
            <Box
              sx={{
                width: 48,
                height: 48,
                borderRadius: 2.5,
                bgcolor: "#F3F2EC",
                display: "grid",
                placeItems: "center",
              }}
            >
              <InboxOutlinedIcon sx={{ fontSize: 26, color: "text.secondary" }} />
            </Box>
            <Typography variant="h6">Henüz hiç başvurun yok</Typography>
            <Typography variant="body2" color="text.secondary" maxWidth={420}>
              İlk staj veya iş başvurunu ekleyerek aşamalarını takip etmeye ve
              ilan analizi yapmaya hemen başlayabilirsin.
            </Typography>
            <Button
              variant="contained"
              startIcon={<AddIcon />}
              onClick={() => setDialogOpen(true)}
              sx={{ mt: 0.5 }}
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
