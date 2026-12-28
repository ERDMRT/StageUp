import AutoAwesomeOutlinedIcon from "@mui/icons-material/AutoAwesomeOutlined";
import DashboardOutlinedIcon from "@mui/icons-material/DashboardOutlined";
import LogoutOutlinedIcon from "@mui/icons-material/LogoutOutlined";
import {
  AppBar,
  Box,
  Button,
  Container,
  Stack,
  Toolbar,
  Typography,
} from "@mui/material";
import { Link as RouterLink, Outlet, useLocation } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";

export function AppLayout() {
  const { user, logout } = useAuth();
  const location = useLocation();

  const isBoardActive = location.pathname === "/";
  const isAnalysisActive = location.pathname.startsWith("/analyses");

  return (
    <Box sx={{ minHeight: "100vh", display: "flex", flexDirection: "column" }}>
      <AppBar
        position="sticky"
        color="default"
        elevation={0}
        sx={{
          bgcolor: "background.paper",
          borderBottom: "1px solid",
          borderColor: "divider",
        }}
      >
        <Container maxWidth="xl">
          <Toolbar disableGutters sx={{ gap: 2, minHeight: 64 }}>
            <Box
              component={RouterLink}
              to="/"
              sx={{
                display: "flex",
                alignItems: "center",
                gap: 1.25,
                textDecoration: "none",
                color: "text.primary",
                mr: 2,
              }}
            >
              <Box
                sx={{
                  width: 34,
                  height: 34,
                  borderRadius: 1.5,
                  bgcolor: "primary.main",
                  color: "primary.contrastText",
                  display: "grid",
                  placeItems: "center",
                  fontWeight: 800,
                  fontSize: "0.9rem",
                }}
              >
                SU
              </Box>
              <Typography variant="h6" sx={{ letterSpacing: "-0.02em" }}>
                StageUp
              </Typography>
            </Box>

            <Stack direction="row" spacing={1} sx={{ flexGrow: 1 }}>
              <Button
                component={RouterLink}
                to="/"
                startIcon={<DashboardOutlinedIcon />}
                color={isBoardActive ? "primary" : "inherit"}
                sx={{
                  bgcolor: isBoardActive ? "rgba(79, 70, 229, 0.1)" : "transparent",
                  color: isBoardActive ? "primary.dark" : "text.secondary",
                }}
              >
                Kanban Panosu
              </Button>
              <Button
                component={RouterLink}
                to="/analyses"
                startIcon={<AutoAwesomeOutlinedIcon />}
                color={isAnalysisActive ? "primary" : "inherit"}
                sx={{
                  bgcolor: isAnalysisActive ? "rgba(79, 70, 229, 0.1)" : "transparent",
                  color: isAnalysisActive ? "primary.dark" : "text.secondary",
                }}
              >
                İlan Analizi
              </Button>
            </Stack>

            <Stack direction="row" spacing={1.5} alignItems="center">
              {user && (
                <Typography
                  variant="body2"
                  color="text.secondary"
                  sx={{ display: { xs: "none", sm: "block" } }}
                >
                  {user.full_name || user.email}
                </Typography>
              )}
              <Button
                variant="outlined"
                color="inherit"
                size="small"
                startIcon={<LogoutOutlinedIcon />}
                onClick={logout}
                sx={{ borderColor: "divider", color: "text.primary" }}
              >
                Çıkış Yap
              </Button>
            </Stack>
          </Toolbar>
        </Container>
      </AppBar>

      <Container maxWidth="xl" sx={{ py: 3, flexGrow: 1 }}>
        <Outlet />
      </Container>
    </Box>
  );
}
