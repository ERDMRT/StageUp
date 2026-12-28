import AddIcon from "@mui/icons-material/Add";
import {
  Alert,
  Box,
  Button,
  Chip,
  CircularProgress,
  FormControl,
  InputLabel,
  MenuItem,
  Paper,
  Select,
  Stack,
  TextField,
  Typography,
} from "@mui/material";
import { useCallback, useEffect, useState, type FormEvent } from "react";
import { ApiError } from "../../api/client";
import { createSkill, deleteSkill, fetchSkills } from "../../api/skills";
import type { Skill, SkillLevel } from "../../types/api";

const LEVEL_LABELS: Record<SkillLevel, string> = {
  beginner: "Başlangıç",
  intermediate: "Orta",
  advanced: "İleri",
};

export function SkillsPanel() {
  const [skills, setSkills] = useState<Skill[]>([]);
  const [loading, setLoading] = useState(true);
  const [name, setName] = useState("");
  const [level, setLevel] = useState<SkillLevel | "">("");
  const [submitting, setSubmitting] = useState(false);
  const [deletingId, setDeletingId] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);

  const loadSkills = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const items = await fetchSkills();
      setSkills(items);
    } catch (err) {
      if (err instanceof ApiError) {
        setError(err.message);
      } else {
        setError("Yetenek profili yüklenemedi.");
      }
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadSkills();
  }, [loadSkills]);

  async function handleAdd(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const trimmed = name.trim();
    if (!trimmed) {
      setError("Lütfen bir yetenek adı girin.");
      return;
    }

    setError(null);
    setSubmitting(true);
    try {
      const created = await createSkill({
        name: trimmed,
        level: level || null,
      });
      setSkills((current) => [...current, created]);
      setName("");
      setLevel("");
    } catch (err) {
      if (err instanceof ApiError) {
        setError(err.message);
      } else {
        setError("Yetenek eklenirken bir hata oluştu.");
      }
    } finally {
      setSubmitting(false);
    }
  }

  async function handleDelete(skillId: number) {
    setError(null);
    setDeletingId(skillId);
    try {
      await deleteSkill(skillId);
      setSkills((current) => current.filter((item) => item.id !== skillId));
    } catch (err) {
      if (err instanceof ApiError) {
        setError(err.message);
      } else {
        setError("Yetenek silinirken bir hata oluştu.");
      }
    } finally {
      setDeletingId(null);
    }
  }

  return (
    <Paper
      elevation={0}
      sx={{
        p: 3,
        borderRadius: 3,
        border: "1px solid",
        borderColor: "divider",
      }}
    >
      <Stack spacing={2}>
        <Box>
          <Typography variant="h6">Yetenek Profilim</Typography>
          <Typography variant="body2" color="text.secondary">
            Uyum yüzdesi bu listedeki yeteneklerle uygulama içinde hesaplanır;
            profiliniz LLM sağlayıcısına gönderilmez.
          </Typography>
        </Box>

        {error && (
          <Alert severity="error" role="alert" onClose={() => setError(null)}>
            {error}
          </Alert>
        )}

        <Box component="form" onSubmit={handleAdd} noValidate>
          <Stack
            direction={{ xs: "column", sm: "row" }}
            spacing={1.5}
            alignItems={{ xs: "stretch", sm: "flex-start" }}
          >
            <TextField
              label="Yetenek Adı"
              placeholder="ör. Python"
              size="small"
              fullWidth
              value={name}
              onChange={(e) => setName(e.target.value)}
              disabled={submitting}
            />
            <FormControl size="small" sx={{ minWidth: { sm: 150 } }}>
              <InputLabel id="skill-level-label">Seviye</InputLabel>
              <Select
                labelId="skill-level-label"
                label="Seviye"
                value={level}
                onChange={(e) => setLevel(e.target.value as SkillLevel | "")}
                disabled={submitting}
              >
                <MenuItem value="">Belirtilmedi</MenuItem>
                <MenuItem value="beginner">Başlangıç</MenuItem>
                <MenuItem value="intermediate">Orta</MenuItem>
                <MenuItem value="advanced">İleri</MenuItem>
              </Select>
            </FormControl>
            <Button
              type="submit"
              variant="contained"
              color="secondary"
              startIcon={
                submitting ? (
                  <CircularProgress size={16} color="inherit" />
                ) : (
                  <AddIcon />
                )
              }
              disabled={submitting}
              sx={{ whiteSpace: "nowrap", height: 40 }}
            >
              Ekle
            </Button>
          </Stack>
        </Box>

        {loading ? (
          <Box sx={{ py: 1 }}>
            <CircularProgress size={22} aria-label="Yetenekler yükleniyor" />
          </Box>
        ) : skills.length === 0 ? (
          <Typography variant="body2" color="text.secondary">
            Henüz yetenek eklemediniz. Uyum skoru hesaplamak için en az bir
            yetenek ekleyin.
          </Typography>
        ) : (
          <Stack direction="row" flexWrap="wrap" gap={1}>
            {skills.map((skill) => {
              const label = skill.level
                ? `${skill.name} · ${LEVEL_LABELS[skill.level]}`
                : skill.name;
              return (
                <Chip
                  key={skill.id}
                  label={label}
                  variant="outlined"
                  color="primary"
                  disabled={deletingId === skill.id}
                  onDelete={() => void handleDelete(skill.id)}
                  sx={{ fontWeight: 600 }}
                />
              );
            })}
          </Stack>
        )}
      </Stack>
    </Paper>
  );
}
