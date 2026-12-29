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
import { MONO_FONT_FAMILY } from "../../theme/theme";
import type { AnalysisResponse } from "../../types/api";

interface AnalysisResultCardProps {
  result: AnalysisResponse;
  linkedApplicationLabel?: string | null;
}

function getScoreMeta(score: number): {
  muiColor: "success" | "warning" | "error";
  hex: string;
  textHex: string;
  label: string;
} {
  if (score >= 70) {
    return {
      muiColor: "success",
      hex: "#10B981",
      textHex: "#065F46",
      label: "Güçlü Uyum",
    };
  }
  if (score >= 40) {
    return {
      muiColor: "warning",
      hex: "#F59E0B",
      textHex: "#92400E",
      label: "Geliştirilebilir",
    };
  }
  return {
    muiColor: "error",
    hex: "#EF4444",
    textHex: "#991B1B",
    label: "Eksikler Var",
  };
}

function normalizeSkillKey(value: string): string {
  return value.trim().toLocaleLowerCase("tr-TR");
}

function MatchScoreRing({ score, color }: { score: number; color: string }) {
  const clamped = Math.max(0, Math.min(100, score));
  const size = 96;
  const stroke = 8;
  const radius = (size - stroke) / 2;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (clamped / 100) * circumference;

  return (
    <Box sx={{ position: "relative", width: size, height: size, flexShrink: 0 }}>
      <Box
        component="svg"
        width={size}
        height={size}
        viewBox={`0 0 ${size} ${size}`}
        aria-hidden="true"
        sx={{ transform: "rotate(-90deg)", display: "block" }}
      >
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke="#E6E4DD"
          strokeWidth={stroke}
        />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke={color}
          strokeWidth={stroke}
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          style={{ transition: "stroke-dashoffset 400ms ease" }}
        />
      </Box>
      <Box
        sx={{
          position: "absolute",
          inset: 0,
          display: "grid",
          placeItems: "center",
        }}
      >
        <Typography
          sx={{
            fontFamily: MONO_FONT_FAMILY,
            fontSize: "1.25rem",
            fontWeight: 600,
            fontVariantNumeric: "tabular-nums",
            color: "#11181C",
            lineHeight: 1,
          }}
        >
          %{clamped}
        </Typography>
      </Box>
    </Box>
  );
}

export function AnalysisResultCard({
  result,
  linkedApplicationLabel,
}: AnalysisResultCardProps) {
  const requiredSet = new Set(result.required_skills.map(normalizeSkillKey));
  const score = result.match_score;
  const meta = score === null ? null : getScoreMeta(score);

  return (
    <Paper
      data-testid="analysis-result-card"
      elevation={0}
      sx={{
        overflow: "hidden",
        borderRadius: 3,
        border: "1px solid",
        borderColor: "divider",
        bgcolor: "#FFFFFF",
      }}
    >
      {/* Koyu mürekkep başlık şeridi */}
      <Box
        sx={{
          px: 3,
          py: 2.25,
          bgcolor: "#11181C",
          color: "#FFFFFF",
          backgroundImage:
            "radial-gradient(360px circle at 92% 0%, rgba(13, 148, 136, 0.25), transparent 65%)",
        }}
      >
        <Stack
          direction="row"
          justifyContent="space-between"
          alignItems="flex-start"
          flexWrap="wrap"
          gap={1.25}
        >
          <Box sx={{ minWidth: 0 }}>
            <Typography
              variant="overline"
              sx={{
                fontFamily: MONO_FONT_FAMILY,
                color: "#5EEAD4",
                fontSize: "0.68rem",
                letterSpacing: "0.08em",
                display: "block",
                mb: 0.4,
              }}
            >
              ANALİZ SONUCU
            </Typography>
            <Typography variant="h6" sx={{ color: "#FFFFFF" }}>
              {result.position || "Pozisyon belirtilmemiş"}
            </Typography>
            <Typography variant="body2" sx={{ color: "#94A3B8", mt: 0.25 }}>
              Deneyim: {result.experience || "Belirtilmemiş"}
            </Typography>
          </Box>
          {result.application_id && (
            <Chip
              icon={<LinkIcon sx={{ color: "#5EEAD4 !important" }} />}
              label={linkedApplicationLabel || `Başvuru #${result.application_id}`}
              size="small"
              component={RouterLink}
              to={`/applications/${result.application_id}`}
              clickable
              sx={{
                bgcolor: "rgba(94, 234, 212, 0.14)",
                color: "#CCFBF1",
                border: "1px solid rgba(94, 234, 212, 0.3)",
                "&:hover": { bgcolor: "rgba(94, 234, 212, 0.24)" },
              }}
            />
          )}
        </Stack>
      </Box>

      <Stack spacing={2.5} sx={{ p: 3 }}>
        {/* Dairesel skor + erişilebilir ilerleme çubuğu */}
        <Box
          sx={{
            p: 2.25,
            borderRadius: 2.5,
            bgcolor: "#FAF9F6",
            border: "1px solid",
            borderColor: "divider",
          }}
        >
          {score === null || !meta ? (
            <Stack spacing={0.75}>
              <Typography variant="subtitle2" fontWeight={700}>
                Uyum Yüzdesi: —
              </Typography>
              <Typography variant="body2" color="text.secondary">
                İlanda ölçülebilir bir yetenek belirtilmediği için uyum yüzdesi
                hesaplanamadı.
              </Typography>
            </Stack>
          ) : (
            <Stack direction="row" spacing={2.5} alignItems="center">
              <MatchScoreRing score={score} color={meta.hex} />
              <Stack spacing={1} sx={{ flexGrow: 1, minWidth: 0 }}>
                <Stack
                  direction="row"
                  justifyContent="space-between"
                  alignItems="center"
                  flexWrap="wrap"
                  gap={1}
                >
                  <Typography variant="subtitle2" fontWeight={700}>
                    Uyum Yüzdesi
                  </Typography>
                  <Chip
                    label={meta.label}
                    size="small"
                    sx={{
                      height: 22,
                      fontSize: "0.7rem",
                      bgcolor: `${meta.hex}1F`,
                      color: meta.textHex,
                    }}
                  />
                </Stack>
                <LinearProgress
                  variant="determinate"
                  value={Math.max(0, Math.min(100, score))}
                  color={meta.muiColor}
                  aria-label={`Uyum yüzdesi %${score}`}
                  sx={{
                    height: 8,
                    borderRadius: 4,
                    bgcolor: "#E6E4DD",
                  }}
                />
                <Typography variant="caption" color="text.secondary">
                  Zorunlu yetenekler tercih edilenlerden daha yüksek ağırlığa
                  sahiptir.
                </Typography>
              </Stack>
            </Stack>
          )}
        </Box>

        <Box>
          <Typography
            variant="subtitle2"
            fontWeight={700}
            sx={{ color: "#065F46", mb: 1.1 }}
          >
            Eşleşen Yetenekler ({result.matched_skills.length})
          </Typography>
          {result.matched_skills.length === 0 ? (
            <Typography variant="body2" color="text.secondary">
              Eşleşen yetenek bulunamadı. Yetenek profilini güncelleyip tekrar
              deneyebilirsin.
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
                  icon={<CheckCircleOutlineIcon sx={{ color: "#059669 !important" }} />}
                  label={skill}
                  sx={{
                    bgcolor: "#ECFDF5",
                    color: "#065F46",
                    border: "1px solid #A7F3D0",
                    fontWeight: 600,
                  }}
                />
              ))}
            </Stack>
          )}
        </Box>

        <Box>
          <Typography
            variant="subtitle2"
            fontWeight={700}
            sx={{ color: "#991B1B", mb: 1.1 }}
          >
            Eksik Yetenekler ({result.missing_skills.length})
          </Typography>
          {result.missing_skills.length === 0 ? (
            <Typography variant="body2" color="text.secondary">
              Eksik yetenek yok — ilanın tüm beklentilerini karşılıyorsun.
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
                      isRequired ? (
                        <HighlightOffIcon sx={{ color: "#DC2626 !important" }} />
                      ) : (
                        <WarningAmberIcon sx={{ color: "#D97706 !important" }} />
                      )
                    }
                    label={
                      isRequired ? `${skill} (Zorunlu)` : `${skill} (Tercih)`
                    }
                    sx={{
                      bgcolor: isRequired ? "#FEF2F2" : "#FFFBEB",
                      color: isRequired ? "#991B1B" : "#92400E",
                      border: "1px solid",
                      borderColor: isRequired ? "#FECACA" : "#FDE68A",
                      fontWeight: 600,
                    }}
                  />
                );
              })}
            </Stack>
          )}
        </Box>

        <Divider />

        <Stack spacing={0.6}>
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
