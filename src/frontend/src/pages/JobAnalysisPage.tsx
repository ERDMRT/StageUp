import AutoAwesomeOutlinedIcon from "@mui/icons-material/AutoAwesomeOutlined";
import DescriptionOutlinedIcon from "@mui/icons-material/DescriptionOutlined";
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
import { MONO_FONT_FAMILY } from "../theme/theme";
import type { AnalysisResponse, Application } from "../types/api";

const MAX_JOB_TEXT_LENGTH = 20_000;

const SAMPLE_JOB_TEXT =
  "Backend Geliştirici Stajyeri arıyoruz. Python ve SQL bilgisi zorunludur. Tercihen FastAPI ve Docker bilmelisin. En az 3 ay proje deneyimi bekliyoruz.";

const EMPTY_STEPS = [
  {
    step: "01",
    title: "İlan metnini yapıştır",
    desc: "Zorunlu ve tercih edilen yetenekler otomatik ayrıştırılır.",
  },
  {
    step: "02",
    title: "Profilinle eşleştir",
    desc: "Yetenek listen yalnızca uygulama içinde skorlanır.",
  },
  {
    step: "03",
    title: "Eksiklerini gör",
    desc: "Uyum yüzdesiyle başvurmadan önce hazırlık planını çıkar.",
  },
];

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
        <Typography variant="h5" sx={{ fontSize: "1.6rem" }}>
          İlan Analizi
        </Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mt: 0.35 }}>
          İlan metnini yapıştır; zorunlu ve tercih edilen yetenekler çıkarılarak
          profilinle uyum yüzdesi hesaplansın.
        </Typography>
      </Box>

      <Box
        sx={{
          display: "grid",
          gridTemplateColumns: { xs: "1fr", lg: "1.08fr 0.92fr" },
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
              bgcolor: "#FFFFFF",
            }}
          >
            <Box component="form" onSubmit={handleSubmit} noValidate>
              <Stack spacing={2.25}>
                <Stack
                  direction="row"
                  justifyContent="space-between"
                  alignItems="center"
                  flexWrap="wrap"
                  gap={1}
                >
                  <Typography variant="h6">İlan Metnini Analiz Et</Typography>
                  <Button
                    type="button"
                    size="small"
                    variant="outlined"
                    startIcon={<DescriptionOutlinedIcon sx={{ fontSize: 15 }} />}
                    onClick={() => setJobText(SAMPLE_JOB_TEXT)}
                    disabled={submitting}
                    sx={{ fontSize: "0.78rem", py: 0.4 }}
                  >
                    Örnek İlan Doldur
                  </Button>
                </Stack>

                {error && (
                  <Alert
                    severity="error"
                    role="alert"
                    onClose={() => setError(null)}
                  >
                    {error}
                  </Alert>
                )}

                <Box>
                  <TextField
                    label="İlan Metni"
                    placeholder="İş veya staj ilanının tam metnini buraya yapıştır..."
                    multiline
                    minRows={7}
                    maxRows={14}
                    required
                    fullWidth
                    value={jobText}
                    onChange={(e) => setJobText(e.target.value)}
                    disabled={submitting}
                    inputProps={{ maxLength: MAX_JOB_TEXT_LENGTH }}
                  />
                  <Typography
                    variant="caption"
                    color="text.secondary"
                    sx={{
                      fontFamily: MONO_FONT_FAMILY,
                      fontVariantNumeric: "tabular-nums",
                      display: "block",
                      textAlign: "right",
                      mt: 0.6,
                    }}
                  >
                    {jobText.length.toLocaleString("tr-TR")} /{" "}
                    {MAX_JOB_TEXT_LENGTH.toLocaleString("tr-TR")}
                  </Typography>
                </Box>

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
                    <LinearProgress
                      color="secondary"
                      aria-label="İlan analiz ediliyor"
                      sx={{ borderRadius: 4 }}
                    />
                    <Typography
                      variant="caption"
                      color="text.secondary"
                      sx={{ display: "block", mt: 0.6 }}
                    >
                      İlan yapay zeka ile inceleniyor, lütfen bekle...
                    </Typography>
                  </Box>
                )}

                <Box>
                  <Button
                    type="submit"
                    variant="contained"
                    size="large"
                    disabled={submitting}
                    sx={{ px: 3 }}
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

        <Box sx={{ position: { lg: "sticky" }, top: { lg: 82 } }}>
          {result ? (
            <AnalysisResultCard
              result={result}
              linkedApplicationLabel={linkedApplicationLabel}
            />
          ) : (
            <Paper
              elevation={0}
              sx={{
                p: 3.5,
                borderRadius: 3,
                border: "1px solid",
                borderColor: "divider",
                bgcolor: "#FFFFFF",
              }}
            >
              <Stack spacing={2.5}>
                <Stack spacing={0.5}>
                  <Typography
                    variant="overline"
                    sx={{
                      fontFamily: MONO_FONT_FAMILY,
                      color: "secondary.dark",
                      fontSize: "0.68rem",
                      letterSpacing: "0.08em",
                    }}
                  >
                    NASIL ÇALIŞIR?
                  </Typography>
                  <Typography variant="h6">Henüz analiz sonucu yok</Typography>
                  <Typography variant="body2" color="text.secondary">
                    Sol taraftan bir ilan metni gönderdiğinde profil uyumun ve
                    eksik yeteneklerin burada görünecek.
                  </Typography>
                </Stack>

                <Stack spacing={1.5}>
                  {EMPTY_STEPS.map((item) => (
                    <Stack
                      key={item.step}
                      direction="row"
                      spacing={1.5}
                      alignItems="flex-start"
                      sx={{
                        p: 1.5,
                        borderRadius: 2,
                        bgcolor: "#FAF9F6",
                        border: "1px solid #F0EEE7",
                      }}
                    >
                      <Typography
                        sx={{
                          fontFamily: MONO_FONT_FAMILY,
                          fontSize: "0.75rem",
                          fontWeight: 600,
                          color: "secondary.dark",
                          bgcolor: "#CCFBF1",
                          px: 0.75,
                          py: 0.25,
                          borderRadius: 1,
                          flexShrink: 0,
                        }}
                      >
                        {item.step}
                      </Typography>
                      <Box>
                        <Typography variant="subtitle2" fontWeight={700}>
                          {item.title}
                        </Typography>
                        <Typography variant="caption" color="text.secondary">
                          {item.desc}
                        </Typography>
                      </Box>
                    </Stack>
                  ))}
                </Stack>
              </Stack>
            </Paper>
          )}
        </Box>
      </Box>
    </Stack>
  );
}
