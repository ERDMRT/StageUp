import AutoAwesomeOutlinedIcon from "@mui/icons-material/AutoAwesomeOutlined";
import {
  Alert,
  Box,
  Button,
  CircularProgress,
  FormControl,
  InputLabel,
  LinearProgress,
  MenuItem,
  Paper,
  Select,
  Stack,
  TextField,
  Typography,
} from "@mui/material";
import { useEffect, useMemo, useState, type FormEvent } from "react";
import { useSearchParams } from "react-router-dom";
import { createAnalysis } from "../api/analyses";
import { fetchApplications } from "../api/applications";
import { ApiError } from "../api/client";
import { AnalysisResultCard } from "../components/analysis/AnalysisResultCard";
import { SkillsPanel } from "../components/analysis/SkillsPanel";
import type { AnalysisResponse, Application } from "../types/api";

const MAX_JOB_TEXT_LENGTH = 20_000;

export function JobAnalysisPage() {
  const [searchParams] = useSearchParams();
  const initialAppId = searchParams.get("applicationId") ?? "";

  const [applications, setApplications] = useState<Application[]>([]);
  const [applicationsLoadError, setApplicationsLoadError] = useState(false);
  const [jobText, setJobText] = useState("");
  const [selectedApplicationId, setSelectedApplicationId] = useState(initialAppId);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<AnalysisResponse | null>(null);

  useEffect(() => {
    let active = true;
    fetchApplications()
      .then((items) => {
        if (active) {
          setApplications(items);
          setApplicationsLoadError(false);
        }
      })
      .catch(() => {
        // Başvuru listesi alınamasa da bağımsız ilan analizi yapılabilir; kullanıcıya bilgi verilir.
        if (active) {
          setApplicationsLoadError(true);
        }
      });
    return () => {
      active = false;
    };
  }, []);

  const selectValue = useMemo(
    () =>
      applications.some((app) => String(app.id) === selectedApplicationId)
        ? selectedApplicationId
        : "",
    [applications, selectedApplicationId],
  );

  const linkedApplicationLabel = useMemo(() => {
    if (!result?.application_id) return null;
    const match = applications.find((item) => item.id === result.application_id);
    return match ? `${match.company} — ${match.position}` : null;
  }, [applications, result]);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    setResult(null);

    const trimmed = jobText.trim();
    if (!trimmed) {
      setError("Lütfen analiz edilecek ilan metnini yapıştırın.");
      return;
    }

    // Ekranda görünen seçici değeri (`selectValue`) ile gönderilen `application_id` birebir eşleşir.
    const appId = selectValue ? Number(selectValue) : null;
    setSubmitting(true);
    try {
      const analysis = await createAnalysis({
        job_text: trimmed,
        application_id: Number.isFinite(appId) && appId ? appId : null,
      });
      setResult(analysis);
    } catch (err) {
      if (err instanceof ApiError) {
        const retryNote =
          err.status === 429 && err.retryAfter
            ? ` (${err.retryAfter} saniye sonra tekrar deneyin.)`
            : "";
        setError(`${err.message}${retryNote}`);
      } else {
        setError("İlan analiz edilirken beklenmeyen bir hata oluştu.");
      }
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <Stack spacing={3}>
      <Box>
        <Typography variant="h5">İlan Analizi</Typography>
        <Typography variant="body2" color="text.secondary">
          İlan metnini yapıştırın; zorunlu ve tercih edilen yetenekler
          çıkarılarak profilinizle uyum yüzdesi hesaplansın.
        </Typography>
      </Box>

      <Box
        sx={{
          display: "grid",
          gridTemplateColumns: { xs: "1fr", lg: "1.1fr 0.9fr" },
          gap: 3,
          alignItems: "start",
        }}
      >
        <Stack spacing={3}>
          <Paper
            elevation={0}
            sx={{
              p: 3,
              borderRadius: 3,
              border: "1px solid",
              borderColor: "divider",
            }}
          >
            <Box component="form" onSubmit={handleSubmit} noValidate>
              <Stack spacing={2.25}>
                <Typography variant="h6">İlan Metnini Analiz Et</Typography>

                {error && (
                  <Alert
                    severity="error"
                    role="alert"
                    onClose={() => setError(null)}
                  >
                    {error}
                  </Alert>
                )}

                <TextField
                  label="İlan Metni"
                  placeholder="İş veya staj ilanının tam metnini buraya yapıştırın..."
                  multiline
                  minRows={7}
                  maxRows={14}
                  required
                  fullWidth
                  value={jobText}
                  onChange={(e) => setJobText(e.target.value)}
                  disabled={submitting}
                  inputProps={{ maxLength: MAX_JOB_TEXT_LENGTH }}
                  helperText={`${jobText.length} / ${MAX_JOB_TEXT_LENGTH.toLocaleString("tr-TR")} karakter`}
                />

                {applicationsLoadError && (
                  <Alert severity="warning">
                    Başvuru listesi yüklenemedi; analizi bağımsız olarak
                    çalıştırabilirsiniz.
                  </Alert>
                )}

                <FormControl fullWidth size="small">
                  <InputLabel id="link-application-label">
                    Başvuruya Bağla (Opsiyonel)
                  </InputLabel>
                  <Select
                    labelId="link-application-label"
                    label="Başvuruya Bağla (Opsiyonel)"
                    value={selectValue}
                    onChange={(e) => setSelectedApplicationId(e.target.value)}
                    disabled={submitting}
                  >
                    <MenuItem value="">Bağımsız analiz (bağlama)</MenuItem>
                    {applications.map((app) => (
                      <MenuItem key={app.id} value={String(app.id)}>
                        {app.company} — {app.position}
                      </MenuItem>
                    ))}
                  </Select>
                </FormControl>

                {submitting && (
                  <Box>
                    <LinearProgress aria-label="İlan analiz ediliyor" />
                    <Typography
                      variant="caption"
                      color="text.secondary"
                      sx={{ display: "block", mt: 0.5 }}
                    >
                      İlan yapay zeka ile inceleniyor, lütfen bekleyin...
                    </Typography>
                  </Box>
                )}

                <Box>
                  <Button
                    type="submit"
                    variant="contained"
                    size="large"
                    disabled={submitting}
                    startIcon={
                      submitting ? (
                        <CircularProgress size={18} color="inherit" />
                      ) : (
                        <AutoAwesomeOutlinedIcon />
                      )
                    }
                  >
                    {submitting ? "Analiz Ediliyor..." : "Analiz Et"}
                  </Button>
                </Box>
              </Stack>
            </Box>
          </Paper>

          <SkillsPanel />
        </Stack>

        <Box>
          {result ? (
            <AnalysisResultCard
              result={result}
              linkedApplicationLabel={linkedApplicationLabel}
            />
          ) : (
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
              <Stack spacing={1.25} alignItems="center">
                <AutoAwesomeOutlinedIcon
                  sx={{ fontSize: 40, color: "text.disabled" }}
                />
                <Typography variant="h6">Henüz analiz sonucu yok</Typography>
                <Typography
                  variant="body2"
                  color="text.secondary"
                  maxWidth={360}
                >
                  Soldaki alana bir ilan metni yapıştırıp &quot;Analiz Et&quot;
                  butonuna bastığınızda uyum yüzdesi, eşleşen ve eksik
                  yetenekler burada görüntülenecektir.
                </Typography>
              </Stack>
            </Paper>
          )}
        </Box>
      </Box>
    </Stack>
  );
}
