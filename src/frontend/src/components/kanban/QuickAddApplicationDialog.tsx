import { useState, type FormEvent } from "react";
import {
  Alert,
  Button,
  CircularProgress,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Stack,
  TextField,
} from "@mui/material";
import { createApplication } from "../../api/applications";
import { ApiError } from "../../api/client";
import type { Application } from "../../types/api";

interface QuickAddApplicationDialogProps {
  open: boolean;
  onClose: () => void;
  onCreated: (application: Application) => void;
}

function getTodayIso(): string {
  return new Date().toISOString().slice(0, 10);
}

export function QuickAddApplicationDialog({
  open,
  onClose,
  onCreated,
}: QuickAddApplicationDialogProps) {
  const [company, setCompany] = useState("");
  const [position, setPosition] = useState("");
  const [appliedAt, setAppliedAt] = useState(getTodayIso);
  const [jobUrl, setJobUrl] = useState("");
  const [notes, setNotes] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  function resetForm() {
    setCompany("");
    setPosition("");
    setAppliedAt(getTodayIso());
    setJobUrl("");
    setNotes("");
    setError(null);
  }

  function handleClose() {
    if (submitting) return;
    resetForm();
    onClose();
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);

    if (!company.trim() || !position.trim() || !appliedAt) {
      setError("Şirket, pozisyon ve başvuru tarihi zorunludur.");
      return;
    }

    setSubmitting(true);
    try {
      const created = await createApplication({
        company: company.trim(),
        position: position.trim(),
        applied_at: appliedAt,
        job_url: jobUrl.trim() || null,
        notes: notes.trim() || null,
      });
      resetForm();
      onCreated(created);
      onClose();
    } catch (err) {
      if (err instanceof ApiError) {
        setError(err.message);
      } else {
        setError("Başvuru kaydedilirken beklenmeyen bir hata oluştu.");
      }
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <Dialog open={open} onClose={handleClose} fullWidth maxWidth="sm">
      <DialogTitle fontWeight={700}>Yeni Başvuru Ekle</DialogTitle>
      <form onSubmit={handleSubmit} noValidate>
        <DialogContent>
          <Stack spacing={2} sx={{ pt: 0.5 }}>
            {error && (
              <Alert severity="error" role="alert">
                {error}
              </Alert>
            )}
            <TextField
              label="Şirket"
              required
              fullWidth
              value={company}
              onChange={(e) => setCompany(e.target.value)}
              disabled={submitting}
            />
            <TextField
              label="Pozisyon"
              required
              fullWidth
              value={position}
              onChange={(e) => setPosition(e.target.value)}
              disabled={submitting}
            />
            <TextField
              label="Başvuru Tarihi"
              type="date"
              required
              fullWidth
              InputLabelProps={{ shrink: true }}
              value={appliedAt}
              onChange={(e) => setAppliedAt(e.target.value)}
              disabled={submitting}
            />
            <TextField
              label="İlan Linki (Opsiyonel)"
              type="url"
              placeholder="https://..."
              fullWidth
              value={jobUrl}
              onChange={(e) => setJobUrl(e.target.value)}
              disabled={submitting}
            />
            <TextField
              label="Notlar (Opsiyonel)"
              multiline
              minRows={3}
              fullWidth
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              disabled={submitting}
            />
          </Stack>
        </DialogContent>
        <DialogActions sx={{ px: 3, pb: 2.5 }}>
          <Button onClick={handleClose} disabled={submitting}>
            Vazgeç
          </Button>
          <Button
            type="submit"
            variant="contained"
            disabled={submitting}
            startIcon={
              submitting ? (
                <CircularProgress size={16} color="inherit" />
              ) : undefined
            }
          >
            {submitting ? "Kaydediliyor..." : "Başvuruyu Kaydet"}
          </Button>
        </DialogActions>
      </form>
    </Dialog>
  );
}
