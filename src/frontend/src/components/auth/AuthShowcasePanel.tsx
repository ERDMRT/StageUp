import CheckCircleOutlineIcon from "@mui/icons-material/CheckCircleOutline";
import { Box, Stack, Typography } from "@mui/material";
import { MONO_FONT_FAMILY } from "../../theme/theme";
import { BrandMark } from "../BrandMark";

const PIPELINE_STEPS = [
  { label: "Başvuruldu", count: "04", color: "#3B82F6", items: ["Trendyol", "Aselsan"] },
  { label: "Mülakat", count: "02", color: "#F59E0B", items: ["Hepsiburada"] },
  { label: "Teklif", count: "01", color: "#10B981", items: ["Getir"] },
];

export function AuthShowcasePanel() {
  return (
    <Box
      sx={{
        display: { xs: "none", md: "flex" },
        flexDirection: "column",
        justifyContent: "space-between",
        p: { md: 5, lg: 6 },
        bgcolor: "#11181C",
        color: "#F8FAFC",
        position: "relative",
        overflow: "hidden",
        backgroundImage: `
          radial-gradient(640px circle at 12% 18%, rgba(13, 148, 136, 0.20), transparent 55%),
          radial-gradient(460px circle at 92% 88%, rgba(37, 99, 235, 0.14), transparent 55%),
          radial-gradient(rgba(255, 255, 255, 0.08) 1px, transparent 1px)
        `,
        backgroundSize: "100% 100%, 100% 100%, 22px 22px",
      }}
    >
      <Box>
        <BrandMark size={32} inverted />
      </Box>

      <Stack spacing={4} sx={{ my: "auto", py: 4, maxWidth: 460 }}>
        <Stack spacing={1.5}>
          <Typography
            variant="overline"
            sx={{
              fontFamily: MONO_FONT_FAMILY,
              color: "#5EEAD4",
              letterSpacing: "0.08em",
              fontSize: "0.72rem",
              fontWeight: 600,
            }}
          >
            KARİYER ÇALIŞMA ALANI
          </Typography>
          <Typography
            variant="h4"
            sx={{
              color: "#FFFFFF",
              fontSize: { md: "1.95rem", lg: "2.35rem" },
              fontWeight: 800,
              letterSpacing: "-0.03em",
              lineHeight: 1.15,
            }}
          >
            Staj ve iş başvurularını tek bir hassas çalışma alanında yönet.
          </Typography>
          <Typography sx={{ color: "#94A3B8", fontSize: "0.96rem", lineHeight: 1.6 }}>
            Başvurularını aşamalarına göre izle, ilan gereksinimlerini yapay zeka ile
            çözümle ve eksik yeteneklerini başvuru öncesi net biçimde gör.
          </Typography>
        </Stack>

        {/* Gerçek ürün dilinden canlı mini önizleme */}
        <Stack spacing={1.75}>
          <Box
            sx={{
              p: 1.75,
              borderRadius: 2.5,
              bgcolor: "rgba(255, 255, 255, 0.04)",
              border: "1px solid rgba(255, 255, 255, 0.10)",
              backdropFilter: "blur(8px)",
            }}
          >
            <Box
              sx={{
                display: "grid",
                gridTemplateColumns: "repeat(3, minmax(0, 1fr))",
                gap: 1.1,
              }}
            >
              {PIPELINE_STEPS.map((col) => (
                <Box
                  key={col.label}
                  sx={{
                    p: 1,
                    borderRadius: 1.75,
                    bgcolor: "rgba(17, 24, 28, 0.65)",
                    border: "1px solid rgba(255, 255, 255, 0.07)",
                  }}
                >
                  <Stack
                    direction="row"
                    alignItems="center"
                    justifyContent="space-between"
                    sx={{ mb: 0.75 }}
                  >
                    <Stack direction="row" alignItems="center" spacing={0.6}>
                      <Box
                        sx={{
                          width: 6,
                          height: 6,
                          borderRadius: "50%",
                          bgcolor: col.color,
                        }}
                      />
                      <Typography sx={{ fontSize: "0.66rem", fontWeight: 700, color: "#E2E8F0" }}>
                        {col.label}
                      </Typography>
                    </Stack>
                    <Typography
                      sx={{
                        fontFamily: MONO_FONT_FAMILY,
                        fontSize: "0.62rem",
                        color: "#94A3B8",
                      }}
                    >
                      {col.count}
                    </Typography>
                  </Stack>
                  <Stack spacing={0.5}>
                    {col.items.map((company) => (
                      <Box
                        key={company}
                        sx={{
                          px: 0.85,
                          py: 0.55,
                          borderRadius: 1.25,
                          bgcolor: "rgba(255, 255, 255, 0.06)",
                          fontSize: "0.68rem",
                          fontWeight: 600,
                          color: "#F8FAFC",
                        }}
                      >
                        {company}
                      </Box>
                    ))}
                  </Stack>
                </Box>
              ))}
            </Box>
          </Box>

          <Box
            sx={{
              p: 1.75,
              borderRadius: 2.5,
              bgcolor: "rgba(255, 255, 255, 0.05)",
              border: "1px solid rgba(94, 234, 212, 0.22)",
              display: "flex",
              alignItems: "center",
              justifyContent: "space-between",
              gap: 2,
            }}
          >
            <Stack spacing={0.75} sx={{ minWidth: 0 }}>
              <Stack direction="row" alignItems="center" spacing={0.75}>
                <CheckCircleOutlineIcon sx={{ fontSize: 15, color: "#5EEAD4" }} />
                <Typography sx={{ fontSize: "0.78rem", fontWeight: 700, color: "#FFFFFF" }}>
                  Backend Geliştirici Stajyeri
                </Typography>
              </Stack>
              <Stack direction="row" spacing={0.6} flexWrap="wrap">
                {["Python", "FastAPI", "SQL"].map((skill, idx) => (
                  <Box
                    key={skill}
                    sx={{
                      px: 0.85,
                      py: 0.25,
                      borderRadius: 1,
                      fontFamily: MONO_FONT_FAMILY,
                      fontSize: "0.64rem",
                      fontWeight: 600,
                      bgcolor:
                        idx < 2 ? "rgba(16, 185, 129, 0.16)" : "rgba(245, 158, 11, 0.16)",
                      color: idx < 2 ? "#6EE7B7" : "#FCD34D",
                      border: "1px solid",
                      borderColor:
                        idx < 2 ? "rgba(16, 185, 129, 0.3)" : "rgba(245, 158, 11, 0.3)",
                    }}
                  >
                    {idx < 2 ? `✓ ${skill}` : `! ${skill}`}
                  </Box>
                ))}
              </Stack>
            </Stack>
            <Box sx={{ textAlign: "right", flexShrink: 0 }}>
              <Typography
                sx={{
                  fontFamily: MONO_FONT_FAMILY,
                  fontSize: "1.45rem",
                  fontWeight: 600,
                  color: "#5EEAD4",
                  lineHeight: 1,
                }}
              >
                %84
              </Typography>
              <Typography sx={{ fontSize: "0.64rem", color: "#94A3B8", mt: 0.35 }}>
                profil uyumu
              </Typography>
            </Box>
          </Box>
        </Stack>
      </Stack>

      <Typography sx={{ fontSize: "0.75rem", color: "#64748B" }}>
        Verilerin yalnızca sana özel saklanır · Yetenek profilin LLM sağlayıcısına gönderilmez.
      </Typography>
    </Box>
  );
}
