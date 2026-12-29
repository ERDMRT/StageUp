import { Alert, Box, Button, CircularProgress, Container, Paper, Stack, Typography } from "@mui/material";
import { Navigate, Outlet, useLocation } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";

export function ProtectedRoute() {
  const { user, token, loading, sessionError, retrySession, logout } = useAuth();
  const location = useLocation();

  if (loading) {
    return (
      <Box
        sx={{
          minHeight: "100vh",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
        }}
      >
        <CircularProgress aria-label="Oturum kontrol ediliyor" />
      </Box>
    );
  }

  if (sessionError && token && !user) {
    return (
      <Box
        sx={{
          minHeight: "100vh",
          display: "flex",
          alignItems: "center",
          py: 6,
        }}
      >
        <Container maxWidth="sm">
          <Paper
            elevation={0}
            sx={{ p: 4, borderRadius: 3, border: "1px solid", borderColor: "divider" }}
          >
            <Stack spacing={2.5}>
              <Typography variant="h6">Oturum doğrulanamadı</Typography>
              <Alert severity="error" role="alert">
                {sessionError}
              </Alert>
              <Typography variant="body2" color="text.secondary">
                Geçici bir sunucu veya bağlantı sorunu nedeniyle oturumunuz kapatılmadı. Tekrar
                deneyebilir ya da çıkış yapabilirsiniz.
              </Typography>
              <Stack direction="row" spacing={1.5}>
                <Button variant="contained" onClick={retrySession}>
                  Tekrar Dene
                </Button>
                <Button variant="outlined" color="inherit" onClick={logout}>
                  Çıkış Yap
                </Button>
              </Stack>
            </Stack>
          </Paper>
        </Container>
      </Box>
    );
  }

  if (!user) {
    return <Navigate to="/login" replace state={{ from: location }} />;
  }

  return <Outlet />;
}
