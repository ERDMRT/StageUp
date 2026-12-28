import CheckCircleOutlineIcon from "@mui/icons-material/CheckCircleOutline";
import HighlightOffIcon from "@mui/icons-material/HighlightOff";
import LinkIcon from "@mui/icons-material/Link";
import WarningAmberIcon from "@mui/icons-material/WarningAmber";
import {
  Box,
  Chip,
  Divider,
  LinearProgress,
  Paper,
  Stack,
  Typography,
} from "@mui/material";
import { Link as RouterLink } from "react-router-dom";
import type { AnalysisResponse } from "../../types/api";

interface AnalysisResultCardProps {
  result: AnalysisResponse;
  linkedApplicationLabel?: string | null;
}

function getScoreColor(score: number): "success" | "warning" | "error" {
  if (score >= 70) return "success";
  if (score >= 40) return "warning";
  return "error";
}

function normalizeSkillKey(value: string): string {
  return value.trim().toLocaleLowerCase("tr-TR");
}

export function AnalysisResultCard({
  result,
  linkedApplicationLabel,
}: AnalysisResultCardProps) {
  const requiredSet = new Set(result.required_skills.map(normalizeSkillKey));
  const score = result.match_score;
  const scoreColor = score === null ? "primary" : getScoreColor(score);

  return (
    <Paper
      data-testid="analysis-result-card"
      elevation={0}
      sx={{
        p: 3,
        borderRadius: 3,
        border: "1px solid",
        borderColor: "divider",
      }}
    >
      <Stack spacing={2.5}>
        <Stack
          direction="row"
          justifyContent="space-between"
          alignItems="center"
          flexWrap="wrap"
          gap={1}
        >
          <Typography variant="h6">Analiz Sonucu</Typography>
          {result.application_id && (
            <Chip
              icon={<LinkIcon />}
              label={linkedApplicationLabel || `Başvuru #${result.application_id}`}
              color="success"
              variant="outlined"
              size="small"
              component={RouterLink}
              to={`/applications/${result.application_id}`}
              clickable
            />
          )}
        </Stack>

        <Box
          sx={{
            p: 2,
            borderRadius: 2,
            bgcolor: "background.default",
            border: "1px solid",
            borderColor: "divider",
          }}
        >
          <Typography variant="subtitle1" fontWeight={700}>
            {result.position || "Pozisyon belirtilmemiş"}
          </Typography>
          <Typography variant="body2" color="text.secondary">
            Deneyim: {result.experience || "Belirtilmemiş"}
          </Typography>
        </Box>

        <Box>
          <Stack
            direction="row"
            justifyContent="space-between"
            alignItems="baseline"
            sx={{ mb: 1 }}
          >
            <Typography variant="subtitle2" fontWeight={700}>
              Uyum Yüzdesi
            </Typography>
            <Typography
              variant="h5"
              color={score === null ? "text.secondary" : `${scoreColor}.dark`}
              fontWeight={800}
            >
              {score === null ? "—" : `%${score}`}
            </Typography>
          </Stack>

          {score === null ? (
            <Typography variant="body2" color="text.secondary">
              İlanda ölçülebilir bir yetenek belirtilmediği için uyum yüzdesi
              hesaplanamadı.
            </Typography>
          ) : (
            <>
              <LinearProgress
                variant="determinate"
                value={Math.max(0, Math.min(100, score))}
                color={scoreColor}
                aria-label={`Uyum yüzdesi %${score}`}
                sx={{ height: 12, borderRadius: 6 }}
              />
              <Typography
                variant="caption"
                color="text.secondary"
                sx={{ display: "block", mt: 0.75 }}
              >
                Zorunlu yetenekler tercih edilenlerden daha yüksek ağırlığa
                sahiptir.
              </Typography>
            </>
          )}
        </Box>

        <Box>
          <Typography
            variant="subtitle2"
            fontWeight={700}
            color="success.dark"
            sx={{ mb: 1 }}
          >
            Eşleşen Yetenekler ({result.matched_skills.length})
          </Typography>
          {result.matched_skills.length === 0 ? (
            <Typography variant="body2" color="text.secondary">
              Eşleşen yetenek bulunamadı.
            </Typography>
          ) : (
            <Stack
              direction="row"
              flexWrap="wrap"
              gap={1}
              data-testid="matched-skills-list"
            >
              {result.matched_skills.map((skill) => (
                <Chip
                  key={`matched-${skill}`}
                  icon={<CheckCircleOutlineIcon />}
                  label={skill}
                  color="success"
                  variant="outlined"
                  sx={{ fontWeight: 600 }}
                />
              ))}
            </Stack>
          )}
        </Box>

        <Box>
          <Typography
            variant="subtitle2"
            fontWeight={700}
            color="error.dark"
            sx={{ mb: 1 }}
          >
            Eksik Yetenekler ({result.missing_skills.length})
          </Typography>
          {result.missing_skills.length === 0 ? (
            <Typography variant="body2" color="text.secondary">
              Eksik yetenek yok! Harika eşleşme.
            </Typography>
          ) : (
            <Stack
              direction="row"
              flexWrap="wrap"
              gap={1}
              data-testid="missing-skills-list"
            >
              {result.missing_skills.map((skill) => {
                const isRequired = requiredSet.has(normalizeSkillKey(skill));
                return (
                  <Chip
                    key={`missing-${skill}`}
                    icon={
                      isRequired ? <HighlightOffIcon /> : <WarningAmberIcon />
                    }
                    label={
                      isRequired ? `${skill} (Zorunlu)` : `${skill} (Tercih)`
                    }
                    color={isRequired ? "error" : "warning"}
                    variant="outlined"
                    sx={{ fontWeight: 600 }}
                  />
                );
              })}
            </Stack>
          )}
        </Box>

        <Divider />

        <Stack spacing={0.5}>
          <Typography variant="caption" color="text.secondary">
            <strong>Zorunlu:</strong>{" "}
            {result.required_skills.length > 0
              ? result.required_skills.join(", ")
              : "Belirtilmemiş"}
          </Typography>
          <Typography variant="caption" color="text.secondary">
            <strong>Tercih edilen:</strong>{" "}
            {result.preferred_skills.length > 0
              ? result.preferred_skills.join(", ")
              : "Belirtilmemiş"}
          </Typography>
        </Stack>
      </Stack>
    </Paper>
  );
}
