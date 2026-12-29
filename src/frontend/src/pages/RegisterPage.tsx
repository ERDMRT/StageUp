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

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export function RegisterPage() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [passwordConfirm, setPasswordConfirm] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);

    const trimmedEmail = email.trim();
    if (!trimmedEmail || !password) {
      setError("E-posta ve şifre alanları zorunludur.");
      return;
    }
    if (!EMAIL_PATTERN.test(trimmedEmail)) {
      setError("Lütfen geçerli bir e-posta adresi girin.");
      return;
    }
    if (password.length < 8) {
      setError("Şifre en az 8 karakter olmalıdır.");
      return;
    }
    if (password !== passwordConfirm) {
      setError("Şifre ve şifre tekrarı birbiriyle eşleşmiyor.");
      return;
    }

    setSubmitting(true);
    try {
      await register({
        email: trimmedEmail,
        password,
        full_name: fullName.trim() || null,
      });
      navigate(resolveRedirectTarget(location.state), { replace: true });
    } catch (err) {
      if (err instanceof ApiError) {
        setError(err.message);
      } else {
        setError("Kayıt sırasında beklenmeyen bir hata oluştu.");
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
                Yeni Hesap Oluştur
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Tüm başvuruların yalnızca sana özel ve güvenli saklanır.
              </Typography>
            </Stack>

            {error && (
              <Alert severity="error" role="alert">
                {error}
              </Alert>
            )}

            <Box component="form" onSubmit={handleSubmit} noValidate>
              <Stack spacing={2}>
                <TextField
                  label="Ad Soyad (Opsiyonel)"
                  name="fullName"
                  autoComplete="name"
                  placeholder="Adın ve soyadın"
                  fullWidth
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  disabled={submitting}
                />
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
                  autoComplete="new-password"
                  helperText="En az 8 karakter"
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
                <TextField
                  label="Şifre Tekrar"
                  type={showPassword ? "text" : "password"}
                  name="passwordConfirm"
                  autoComplete="new-password"
                  required
                  fullWidth
                  value={passwordConfirm}
                  onChange={(e) => setPasswordConfirm(e.target.value)}
                  disabled={submitting}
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
                  {submitting ? "Hesap oluşturuluyor..." : "Kayıt Ol"}
                </Button>
              </Stack>
            </Box>

            <Divider />

            <Typography variant="body2" textAlign="center" color="text.secondary">
              Zaten hesabın var mı?{" "}
              <Link component={RouterLink} to="/login" fontWeight={700}>
                Giriş Yap
              </Link>
            </Typography>
          </Stack>
        </Box>
      </Box>
    </Box>
  );
}
