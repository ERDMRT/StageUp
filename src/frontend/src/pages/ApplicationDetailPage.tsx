import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import AutoAwesomeOutlinedIcon from "@mui/icons-material/AutoAwesomeOutlined";
import DeleteOutlineIcon from "@mui/icons-material/DeleteOutline";
import RefreshIcon from "@mui/icons-material/Refresh";
import {
  Alert,
  Box,
  Button,
  Chip,
  CircularProgress,
  Paper,
  Skeleton,
  Stack,
  Typography,
} from "@mui/material";
import { useCallback, useEffect, useState, type FormEvent, type ReactNode } from "react";
import { Link as RouterLink, useNavigate, useParams } from "react-router-dom";
import { fetchApplication, updateApplication } from "../api/applications";
import { ApiError } from "../api/client";
import { ApplicationFormFields } from "../components/applications/ApplicationFormFields";
import { DeleteApplicationDialog } from "../components/applications/DeleteApplicationDialog";
import { StatusTimeline } from "../components/applications/StatusTimeline";
import { KANBAN_COLUMNS } from "../constants/applicationStatus";
import { useApplicationForm } from "../hooks/useApplicationForm";
import type { Application } from "../types/api";
import { formValuesFrom, toUpdateInput } from "../utils/applicationForm";

const MAX_APPLICATION_ID = 2 ** 31 - 1;

function parseApplicationId(raw: string | undefined): number | null {
  if (!raw || !/^\d+$/.test(raw)) return null;
  const id = Number(raw);
  return id > 0 && id <= MAX_APPLICATION_ID ? id : null;
}

function BackToBoardButton() {
  return (
    <Button
      component={RouterLink}
      to="/"
      size="small"
      startIcon={<ArrowBackIcon />}
      sx={{ alignSelf: "flex-start", color: "text.secondary" }}
    >
      Panoya Dön
    </Button>
  );
}

function Panel({ title, children }: { title: string; children: ReactNode }) {
  return (
    <Paper
      elevation={0}
      sx={{ p: 3, borderRadius: 3, border: "1px solid", borderColor: "divider" }}
    >
      <Typography variant="h6" sx={{ mb: 2 }}>
        {title}
      </Typography>
      {children}
    </Paper>
  );
}

function StatusChip({ application }: { application: Application }) {
  const meta = KANBAN_COLUMNS.find((column) => column.status === application.status);
  return (
    <Chip
      data-testid="application-status"
      size="small"
      label={meta?.label ?? application.status}
      sx={{ bgcolor: meta?.badgeBg, color: meta?.badgeColor, fontWeight: 700 }}
    />
  );
}

function ApplicationDetail({ initial }: { initial: Application }) {
  const navigate = useNavigate();
  const [application, setApplication] = useState(initial);
  const { values, errors, setField, reset, validate } = useApplicationForm(() =>
    formValuesFrom(initial),
  );
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);
  const [saveError, setSaveError] = useState<string | null>(null);
  const [deleteOpen, setDeleteOpen] = useState(false);
  // Yarım yazılmış tarih React'e hiç ulaşmaz; vazgeçilince ekrandan silinmesi için alanlar yeniden kurulur.
  const [fieldsKey, setFieldsKey] = useState(0);

  function clearMessages() {
    setSaved(false);
    setSaveError(null);
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    clearMessages();
    if (!validate(event.currentTarget)) return;

    setSaving(true);
    try {
      const updated = await updateApplication(application.id, toUpdateInput(values));
      setApplication(updated);
      reset(formValuesFrom(updated));
      setSaved(true);
    } catch (err) {
      setSaveError(
        err instanceof ApiError ? err.message : "Değişiklikler kaydedilemedi. Lütfen tekrar deneyin.",
      );
    } finally {
      setSaving(false);
    }
  }

  return (
    <Stack spacing={3}>
      <BackToBoardButton />

      <Stack
        direction={{ xs: "column", sm: "row" }}
        justifyContent="space-between"
        alignItems={{ xs: "flex-start", sm: "center" }}
        spacing={1.5}
      >
        <Box sx={{ minWidth: 0, overflowWrap: "anywhere" }}>
          <Typography variant="h5" sx={{ fontSize: "1.6rem" }}>
            {application.company}
          </Typography>
          <Stack direction="row" gap={1} alignItems="center" flexWrap="wrap" sx={{ mt: 0.5 }}>
            <Typography variant="body2" color="text.secondary">
              {application.position}
            </Typography>
            <StatusChip application={application} />
          </Stack>
        </Box>
        <Button
          component={RouterLink}
          to={`/analyses?applicationId=${application.id}`}
          variant="outlined"
          color="inherit"
          startIcon={<AutoAwesomeOutlinedIcon />}
          sx={{ flexShrink: 0 }}
        >
          İlanı Analiz Et
        </Button>
      </Stack>

      <Box
        sx={{
          display: "grid",
          gridTemplateColumns: { xs: "minmax(0, 1fr)", md: "minmax(0, 1.7fr) minmax(0, 1fr)" },
          gap: 3,
          alignItems: "start",
        }}
      >
        <Panel title="Başvuru Bilgileri">
          <form onSubmit={(event) => void handleSubmit(event)} noValidate>
            <Stack spacing={2}>
              {saved && (
                <Alert severity="success" role="status">
                  Değişiklikler kaydedildi.
                </Alert>
              )}
              {saveError && (
                <Alert severity="error" role="alert">
                  {saveError}
                </Alert>
              )}
              <Typography variant="body2" color="text.secondary">
                Başvurunun durumu buradan değil, panodan değiştirilir.
              </Typography>
              <ApplicationFormFields
                key={fieldsKey}
                values={values}
                errors={errors}
                onChange={(field, value) => {
                  clearMessages();
                  setField(field, value);
                }}
                disabled={saving}
                showInterview
              />
              <Stack direction="row" gap={1} flexWrap="wrap" justifyContent="flex-end">
                <Button
                  color="error"
                  startIcon={<DeleteOutlineIcon />}
                  onClick={() => setDeleteOpen(true)}
                  disabled={saving}
                  sx={{ mr: "auto" }}
                >
                  Başvuruyu Sil
                </Button>
                <Button
                  onClick={() => {
                    clearMessages();
                    reset(formValuesFrom(application));
                    setFieldsKey((current) => current + 1);
                  }}
                  disabled={saving}
                >
                  Vazgeç
                </Button>
                <Button
                  type="submit"
                  variant="contained"
                  disabled={saving}
                  startIcon={saving ? <CircularProgress size={16} color="inherit" /> : undefined}
                >
                  {saving ? "Kaydediliyor..." : "Kaydet"}
                </Button>
              </Stack>
            </Stack>
          </form>
        </Panel>

        <Panel title="Durum Geçmişi">
          <StatusTimeline applicationId={application.id} />
        </Panel>
      </Box>

      <DeleteApplicationDialog
        application={application}
        open={deleteOpen}
        onClose={() => setDeleteOpen(false)}
        onDeleted={() => navigate("/", { replace: true })}
      />
    </Stack>
  );
}

function NotFound() {
  return (
    <Stack spacing={2}>
      <BackToBoardButton />
      <Typography variant="h6">Başvuru bulunamadı.</Typography>
    </Stack>
  );
}

function ApplicationLoader({ applicationId }: { applicationId: number }) {
  const [application, setApplication] = useState<Application | null>(null);
  const [error, setError] = useState<{ message: string; notFound: boolean } | null>(null);

  const load = useCallback(async () => {
    setError(null);
    try {
      setApplication(await fetchApplication(applicationId));
    } catch (err) {
      setError(
        err instanceof ApiError
          ? { message: err.message, notFound: err.status === 404 }
          : { message: "Başvuru yüklenirken bir hata oluştu.", notFound: false },
      );
    }
  }, [applicationId]);

  useEffect(() => {
    void load();
  }, [load]);

  if (application) return <ApplicationDetail initial={application} />;
  if (error?.notFound) return <NotFound />;
  if (error) {
    return (
      <Stack spacing={2}>
        <BackToBoardButton />
        <Alert
          severity="error"
          role="alert"
          action={
            <Button
              color="inherit"
              size="small"
              startIcon={<RefreshIcon />}
              onClick={() => void load()}
            >
              Tekrar Dene
            </Button>
          }
        >
          {error.message}
        </Alert>
      </Stack>
    );
  }
  return <Skeleton variant="rounded" height={420} sx={{ borderRadius: 3 }} />;
}

export function ApplicationDetailPage() {
  const applicationId = parseApplicationId(useParams().id);
  // `key`: adres başka bir başvuruya değişirse önceki başvurunun formu ekranda kalmaz.
  return applicationId === null ? (
    <NotFound />
  ) : (
    <ApplicationLoader key={applicationId} applicationId={applicationId} />
  );
}
