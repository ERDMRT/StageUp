import {
  Alert,
  Button,
  CircularProgress,
  Dialog,
  DialogActions,
  DialogContent,
  DialogContentText,
  DialogTitle,
} from "@mui/material";
import { useState } from "react";
import { deleteApplication } from "../../api/applications";
import { ApiError } from "../../api/client";
import type { Application } from "../../types/api";

interface DeleteApplicationDialogProps {
  application: Application;
  open: boolean;
  onClose: () => void;
  onDeleted: () => void;
}

export function DeleteApplicationDialog({
  application,
  open,
  onClose,
  onDeleted,
}: DeleteApplicationDialogProps) {
  const [deleting, setDeleting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  function handleClose() {
    if (deleting) return;
    setError(null);
    onClose();
  }

  async function handleDelete() {
    setError(null);
    setDeleting(true);
    try {
      await deleteApplication(application.id);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Başvuru silinemedi. Lütfen tekrar deneyin.");
      setDeleting(false);
      return;
    }
    onDeleted();
  }

  return (
    <Dialog open={open} onClose={handleClose} aria-labelledby="delete-application-title">
      <DialogTitle id="delete-application-title" fontWeight={700}>
        Başvuru silinsin mi?
      </DialogTitle>
      <DialogContent>
        {error && (
          <Alert severity="error" role="alert" sx={{ mb: 2 }}>
            {error}
          </Alert>
        )}
        <DialogContentText>
          <strong>
            {application.company} — {application.position}
          </strong>{" "}
          başvurusu ve durum geçmişi kalıcı olarak silinecek. Bu işlem geri alınamaz.
        </DialogContentText>
      </DialogContent>
      <DialogActions sx={{ px: 3, pb: 2.5 }}>
        <Button onClick={handleClose} disabled={deleting} autoFocus>
          Vazgeç
        </Button>
        <Button
          onClick={() => void handleDelete()}
          color="error"
          variant="contained"
          disabled={deleting}
          startIcon={deleting ? <CircularProgress size={16} color="inherit" /> : undefined}
        >
          {deleting ? "Siliniyor..." : "Evet, Sil"}
        </Button>
      </DialogActions>
    </Dialog>
  );
}
