import AutoAwesomeOutlinedIcon from "@mui/icons-material/AutoAwesomeOutlined";
import DashboardOutlinedIcon from "@mui/icons-material/DashboardOutlined";
import LogoutOutlinedIcon from "@mui/icons-material/LogoutOutlined";
import SearchIcon from "@mui/icons-material/Search";
import {
  AppBar,
  Avatar,
  Box,
  Button,
  Container,
  Stack,
  Toolbar,
  Tooltip,
  Typography,
} from "@mui/material";
import { useEffect, useState } from "react";
import { Link as RouterLink, Outlet, useLocation } from "react-router-dom";
import { fetchJobSearchAvailability } from "../api/jobs";
import { useAuth } from "../auth/AuthContext";
import { BrandMark } from "./BrandMark";

function getInitials(nameOrEmail: string): string {
  const parts = nameOrEmail.trim().split(/[\s.@]+/).filter(Boolean);
  if (parts.length >= 2) {
    return `${parts[0][0]}${parts[1][0]}`.toLocaleUpperCase("tr-TR");
  }
  return (parts[0]?.slice(0, 2) || "SU").toLocaleUpperCase("tr-TR");
}

export function AppLayout() {
  const { user, logout } = useAuth();
  const location = useLocation();

  const isBoardActive = location.pathname === "/";
  const isAnalysisActive = location.pathname.startsWith("/analyses");
  const isJobSearchActive = location.pathname.startsWith("/jobs");
  const displayName = user?.full_name || user?.email || "";

  // Sunucuda anahtar tanımlı değilse ilan araması kapalıdır; bağlantısı da gösterilmez.
  const [jobSearchAvailable, setJobSearchAvailable] = useState(false);
  useEffect(() => {
    let active = true;
    fetchJobSearchAvailability()
      .then((available) => active && setJobSearchAvailable(available))
      .catch(() => {});
    return () => {
      active = false;
    };
  }, []);

  return (
    <Box sx={{ minHeight: "100vh", display: "flex", flexDirection: "column" }}>
      <AppBar
        position="sticky"
        color="transparent"
        elevation={0}
        sx={{
          bgcolor: "rgba(250, 249, 246, 0.88)",
          backdropFilter: "blur(12px)",
          borderBottom: "1px solid",
          borderColor: "divider",
        }}
      >
        <Container maxWidth="xl">
          <Toolbar
            disableGutters
            sx={{
              minHeight: "58px !important",
              display: "flex",
              alignItems: "center",
              justifyContent: "space-between",
              gap: 2,
            }}
          >
            <Box
              component={RouterLink}
              to="/"
              sx={{
                display: "inline-flex",
                alignItems: "center",
                textDecoration: "none",
              }}
            >
              <BrandMark size={28} />
            </Box>

            <Stack
              direction="row"
              spacing={0.5}
              sx={{
                p: 0.4,
                borderRadius: 2.25,
                bgcolor: "#EFECE4",
                border: "1px solid",
                borderColor: "divider",
              }}
            >
              <Button
                component={RouterLink}
                to="/"
                size="small"
                startIcon={<DashboardOutlinedIcon sx={{ fontSize: 17 }} />}
                sx={{
                  px: 1.5,
                  py: 0.55,
                  borderRadius: 1.75,
                  fontSize: "0.84rem",
                  bgcolor: isBoardActive ? "#FFFFFF" : "transparent",
                  color: isBoardActive ? "text.primary" : "text.secondary",
                  boxShadow: isBoardActive
                    ? "0 1px 2px rgba(17, 24, 28, 0.08)"
                    : "none",
                  "&:hover": {
                    bgcolor: isBoardActive ? "#FFFFFF" : "rgba(255, 255, 255, 0.55)",
                    color: "text.primary",
                  },
                }}
              >
                Kanban Panosu
              </Button>
              <Button
                component={RouterLink}
                to="/analyses"
                size="small"
                startIcon={<AutoAwesomeOutlinedIcon sx={{ fontSize: 17 }} />}
                sx={{
                  px: 1.5,
                  py: 0.55,
                  borderRadius: 1.75,
                  fontSize: "0.84rem",
                  bgcolor: isAnalysisActive ? "#FFFFFF" : "transparent",
                  color: isAnalysisActive ? "text.primary" : "text.secondary",
                  boxShadow: isAnalysisActive
                    ? "0 1px 2px rgba(17, 24, 28, 0.08)"
                    : "none",
                  "&:hover": {
                    bgcolor: isAnalysisActive ? "#FFFFFF" : "rgba(255, 255, 255, 0.55)",
                    color: "text.primary",
                  },
                }}
              >
                İlan Analizi
              </Button>
              {jobSearchAvailable && (
                <Button
                  component={RouterLink}
                  to="/jobs"
                  size="small"
                  startIcon={<SearchIcon sx={{ fontSize: 17 }} />}
                  sx={{
                    // Dar ekranda üst menüye üçüncü bağlantı sığmıyor.
                    display: { xs: "none", md: "inline-flex" },
                    px: 1.5,
                    py: 0.55,
                    borderRadius: 1.75,
                    fontSize: "0.84rem",
                    bgcolor: isJobSearchActive ? "#FFFFFF" : "transparent",
                    color: isJobSearchActive ? "text.primary" : "text.secondary",
                    boxShadow: isJobSearchActive ? "0 1px 2px rgba(17, 24, 28, 0.08)" : "none",
                    "&:hover": {
                      bgcolor: isJobSearchActive ? "#FFFFFF" : "rgba(255, 255, 255, 0.55)",
                      color: "text.primary",
                    },
                  }}
                >
                  İlan Ara
                </Button>
              )}
            </Stack>

            <Stack direction="row" spacing={1.25} alignItems="center">
              {user && (
                <Stack
                  direction="row"
                  spacing={1}
                  alignItems="center"
                  sx={{ display: { xs: "none", sm: "flex" } }}
                >
                  <Avatar
                    sx={{
                      width: 28,
                      height: 28,
                      fontSize: "0.7rem",
                      fontWeight: 700,
                      bgcolor: "#11181C",
                      color: "#FFFFFF",
                    }}
                  >
                    {getInitials(displayName)}
                  </Avatar>
                  <Typography
                    variant="body2"
                    fontWeight={600}
                    color="text.primary"
                    sx={{ maxWidth: 180 }}
                    noWrap
                  >
                    {displayName}
                  </Typography>
                </Stack>
              )}
              <Tooltip title="Oturumu kapat">
                <Button
                  variant="outlined"
                  color="inherit"
                  size="small"
                  startIcon={<LogoutOutlinedIcon sx={{ fontSize: 16 }} />}
                  onClick={logout}
                  sx={{
                    borderColor: "divider",
                    bgcolor: "#FFFFFF",
                    color: "text.primary",
                    fontSize: "0.8rem",
                    px: 1.25,
                  }}
                >
                  Çıkış Yap
                </Button>
              </Tooltip>
            </Stack>
          </Toolbar>
        </Container>
      </AppBar>

      <Container maxWidth="xl" sx={{ py: { xs: 2.5, md: 3.5 }, flexGrow: 1 }}>
        <Outlet />
      </Container>
    </Box>
  );
}
