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
} from "@mui/material";
import { createApplication } from "../../api/applications";
import { ApiError } from "../../api/client";
import { useApplicationForm } from "../../hooks/useApplicationForm";
import type { Application } from "../../types/api";
import { emptyFormValues, toCreateInput } from "../../utils/applicationForm";
import { ApplicationFormFields } from "../applications/ApplicationFormFields";

interface QuickAddApplicationDialogProps {
  open: boolean;
  onClose: () => void;
  onCreated: (application: Application) => void;
}

export function QuickAddApplicationDialog({
  open,
  onClose,
  onCreated,
}: QuickAddApplicationDialogProps) {
  const { values, errors, setField, reset, validate } = useApplicationForm(() => emptyFormValues());
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  function resetForm() {
    reset(emptyFormValues());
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
    if (!validate(event.currentTarget)) return;

    setSubmitting(true);
    try {
      const created = await createApplication(toCreateInput(values));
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
      <form onSubmit={(event) => void handleSubmit(event)} noValidate>
        <DialogContent>
          <Stack spacing={2} sx={{ pt: 0.5 }}>
            {error && (
              <Alert severity="error" role="alert">
                {error}
              </Alert>
            )}
            <ApplicationFormFields
              values={values}
              errors={errors}
              onChange={setField}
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
