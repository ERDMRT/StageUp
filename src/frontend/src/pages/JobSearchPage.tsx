import AddTaskIcon from "@mui/icons-material/AddTask";
import OpenInNewIcon from "@mui/icons-material/OpenInNew";
import SearchIcon from "@mui/icons-material/Search";
import {
  Alert,
  Box,
  Button,
  Chip,
  CircularProgress,
  Link,
  Paper,
  Stack,
  TextField,
  Typography,
} from "@mui/material";
import { useState, type FormEvent } from "react";
import { Link as RouterLink } from "react-router-dom";
import { createApplication } from "../api/applications";
import { ApiError } from "../api/client";
import { searchJobs } from "../api/jobs";
import type { JobListing, JobSearchResult } from "../types/api";

const UNKNOWN_COMPANY = "Şirket belirtilmemiş";

/** Yerel saat dilimine göre YYYY-MM-DD (`toISOString()` gece yarısından sonra önceki günü verebilir). */
function todayIso(): string {
  return new Date().toLocaleDateString("sv-SE");
}

function formatDate(iso: string): string {
  return iso.split("-").reverse().join(".");
}

function errorMessage(err: unknown, fallback: string): string {
  return err instanceof ApiError ? err.message : fallback;
}

export function JobSearchPage() {
  const [keywords, setKeywords] = useState("");
  const [location, setLocation] = useState("");
  const [result, setResult] = useState<JobSearchResult | null>(null);
  const [searching, setSearching] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [addingId, setAddingId] = useState<string | null>(null);
  const [addedIds, setAddedIds] = useState<ReadonlySet<string>>(new Set());

  async function handleSearch(event: FormEvent) {
    event.preventDefault();
    if (!keywords.trim()) {
      setError("Aramak için bir anahtar kelime yaz.");
      return;
    }
    setSearching(true);
    setError(null);
    setResult(null);
    try {
      setResult(await searchJobs(keywords.trim(), location.trim()));
    } catch (err) {
      setError(errorMessage(err, "İlanlar aranamadı. Lütfen tekrar dene."));
    } finally {
      setSearching(false);
    }
  }

  async function handleAdd(job: JobListing) {
    setAddingId(job.id);
    setError(null);
    try {
      await createApplication({
        company: job.company ?? UNKNOWN_COMPANY,
        position: job.title,
        job_url: job.link,
        applied_at: todayIso(),
      });
      setAddedIds((current) => new Set(current).add(job.id));
    } catch (err) {
      setError(errorMessage(err, "Başvuru panoya eklenemedi. Lütfen tekrar dene."));
    } finally {
      setAddingId(null);
    }
  }

  return (
    <Stack spacing={3}>
      <Box>
        <Typography variant="h5" sx={{ fontSize: "1.6rem" }}>
          İlan Ara
        </Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mt: 0.35 }}>
          İlanı bul, başvur ve tek tıkla panona ekle. Uyum yüzdesi için ilanın tam metnini{" "}
          <Link component={RouterLink} to="/analyses">
            İlan Analizi
          </Link>{" "}
          sayfasına yapıştır; buradaki metin yalnızca özettir.
        </Typography>
      </Box>

      <Paper
        component="form"
        onSubmit={handleSearch}
        noValidate
        elevation={0}
        sx={{ p: 2.5, borderRadius: 3, border: "1px solid", borderColor: "divider" }}
      >
        <Stack direction={{ xs: "column", sm: "row" }} spacing={1.5}>
          <TextField
            label="Anahtar Kelime"
            placeholder="yazılım stajyeri"
            size="small"
            required
            fullWidth
            value={keywords}
            onChange={(e) => setKeywords(e.target.value)}
            inputProps={{ maxLength: 100 }}
          />
          <TextField
            label="Şehir"
            placeholder="Tüm Türkiye"
            size="small"
            value={location}
            onChange={(e) => setLocation(e.target.value)}
            inputProps={{ maxLength: 100 }}
            sx={{ minWidth: { sm: 200 } }}
          />
          <Button
            type="submit"
            variant="contained"
            disabled={searching}
            startIcon={searching ? <CircularProgress size={16} color="inherit" /> : <SearchIcon />}
            sx={{ px: 3, flexShrink: 0 }}
          >
            {searching ? "Aranıyor..." : "Ara"}
          </Button>
        </Stack>
      </Paper>

      {error && (
        <Alert severity="error" role="alert" onClose={() => setError(null)}>
          {error}
        </Alert>
      )}

      {result && result.jobs.length === 0 && (
        <Alert severity="info">Bu aramaya uygun ilan bulunamadı. Daha genel bir kelime dene.</Alert>
      )}

      {result && result.jobs.length > 0 && (
        <Stack spacing={1.5}>
          <Typography variant="body2" color="text.secondary">
            {result.total.toLocaleString("tr-TR")} ilandan ilk {result.jobs.length} tanesi. İlanlar{" "}
            <Link href="https://tr.jooble.org" target="_blank" rel="noopener noreferrer">
              Jooble
            </Link>{" "}
            tarafından sağlanır.
          </Typography>
          {result.jobs.map((job) => {
            const added = addedIds.has(job.id);
            return (
              <Paper
                key={job.id}
                component="article"
                aria-label={job.title}
                elevation={0}
                sx={{ p: 2.25, borderRadius: 3, border: "1px solid", borderColor: "divider" }}
              >
                <Stack
                  direction={{ xs: "column", md: "row" }}
                  spacing={2}
                  justifyContent="space-between"
                  alignItems={{ md: "center" }}
                >
                  <Box sx={{ minWidth: 0 }}>
                    <Stack direction="row" gap={1} flexWrap="wrap" alignItems="center">
                      <Typography variant="subtitle1">{job.title}</Typography>
                      {job.employment_type && <Chip size="small" label={job.employment_type} />}
                    </Stack>
                    <Typography variant="body2" color="text.secondary">
                      {[
                        job.company ?? UNKNOWN_COMPANY,
                        job.location,
                        job.updated_at && formatDate(job.updated_at),
                        job.source,
                      ]
                        .filter(Boolean)
                        .join(" · ")}
                    </Typography>
                    <Typography variant="body2" sx={{ mt: 0.75, overflowWrap: "anywhere" }}>
                      {job.snippet}
                    </Typography>
                  </Box>
                  <Stack direction={{ xs: "row", md: "column" }} spacing={1} sx={{ flexShrink: 0 }}>
                    <Button
                      href={job.link}
                      target="_blank"
                      rel="noopener noreferrer"
                      variant="outlined"
                      color="inherit"
                      size="small"
                      startIcon={<OpenInNewIcon />}
                    >
                      İlanı Aç
                    </Button>
                    <Button
                      variant="contained"
                      color="secondary"
                      size="small"
                      startIcon={<AddTaskIcon />}
                      disabled={added || addingId !== null}
                      onClick={() => void handleAdd(job)}
                    >
                      {added ? "Panoda" : "Başvurdum, Ekle"}
                    </Button>
                  </Stack>
                </Stack>
              </Paper>
            );
          })}
        </Stack>
      )}
    </Stack>
  );
}
