import VisibilityOffOutlinedIcon from "@mui/icons-material/VisibilityOffOutlined";
import VisibilityOutlinedIcon from "@mui/icons-material/VisibilityOutlined";
import {
  Alert,
  Box,
  Button,
  CircularProgress,
  Divider,
  IconButton,
  InputAdornment,
  Link,
  Stack,
  TextField,
  Typography,
} from "@mui/material";
import { useState, type FormEvent } from "react";
import { Link as RouterLink, useLocation, useNavigate } from "react-router-dom";
import { ApiError } from "../api/client";
import { useAuth } from "../auth/AuthContext";
import { AuthShowcasePanel } from "../components/auth/AuthShowcasePanel";
import { BrandMark } from "../components/BrandMark";
import { resolveRedirectTarget } from "../utils/redirect";

export function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);

    if (!email.trim() || !password) {
      setError("Lütfen e-posta adresinizi ve şifrenizi girin.");
      return;
    }

    setSubmitting(true);
    try {
      await login({ email: email.trim(), password });
      navigate(resolveRedirectTarget(location.state), { replace: true });
    } catch (err) {
      if (err instanceof ApiError) {
        const retryNote =
          err.status === 429 && err.retryAfter
            ? ` (${err.retryAfter} saniye sonra tekrar deneyin.)`
            : "";
        setError(`${err.message}${retryNote}`);
      } else {
        setError("Giriş sırasında beklenmeyen bir hata oluştu.");
      }
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <Box
      sx={{
        minHeight: "100vh",
        display: "grid",
        gridTemplateColumns: { xs: "1fr", md: "1.05fr 1fr" },
        bgcolor: "background.default",
      }}
    >
      <AuthShowcasePanel />

      <Box
        sx={{
          display: "flex",
          flexDirection: "column",
          justifyContent: "center",
          alignItems: "center",
          px: { xs: 3, sm: 6 },
          py: 6,
        }}
      >
        <Box sx={{ width: "100%", maxWidth: 400 }}>
          <Stack spacing={3}>
            <Box sx={{ display: { xs: "block", md: "none" }, mb: 0.5 }}>
              <BrandMark size={30} />
            </Box>

            <Stack spacing={0.75}>
              <Typography variant="h4" sx={{ fontSize: "1.85rem" }}>
                StageUp&apos;a Giriş Yap
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Devam etmek için e-posta adresin ve şifrenle oturum aç.
              </Typography>
            </Stack>

            {error && (
              <Alert severity="error" role="alert">
                {error}
              </Alert>
            )}

            <Box component="form" onSubmit={handleSubmit} noValidate>
              <Stack spacing={2.25}>
                <TextField
                  label="E-posta Adresi"
                  type="email"
                  name="email"
                  autoComplete="email"
                  placeholder="ornek@universite.edu.tr"
                  required
                  fullWidth
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  disabled={submitting}
                />
                <TextField
                  label="Şifre"
                  type={showPassword ? "text" : "password"}
                  name="password"
                  autoComplete="current-password"
                  required
                  fullWidth
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  disabled={submitting}
                  InputProps={{
                    endAdornment: (
                      <InputAdornment position="end">
                        <IconButton
                          aria-label={showPassword ? "Parolayı gizle" : "Parolayı göster"}
                          onClick={() => setShowPassword((prev) => !prev)}
                          edge="end"
                          size="small"
                          tabIndex={-1}
                        >
                          {showPassword ? (
                            <VisibilityOffOutlinedIcon fontSize="small" />
                          ) : (
                            <VisibilityOutlinedIcon fontSize="small" />
                          )}
                        </IconButton>
                      </InputAdornment>
                    ),
                  }}
                />
                <Button
                  type="submit"
                  variant="contained"
                  size="large"
                  fullWidth
                  disabled={submitting}
                  sx={{ py: 1.25, mt: 0.5 }}
                  startIcon={
                    submitting ? (
                      <CircularProgress size={18} color="inherit" />
                    ) : undefined
                  }
                >
                  {submitting ? "Giriş yapılıyor..." : "Giriş Yap"}
                </Button>
              </Stack>
            </Box>

            <Divider />

            <Typography variant="body2" textAlign="center" color="text.secondary">
              Hesabın yok mu?{" "}
              <Link component={RouterLink} to="/register" fontWeight={700}>
                Kayıt Ol
              </Link>
            </Typography>
          </Stack>
        </Box>
      </Box>
    </Box>
  );
}
