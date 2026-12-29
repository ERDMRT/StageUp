import { Box, CircularProgress } from "@mui/material";
import { Navigate, Outlet, useLocation } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";
import { resolveRedirectTarget } from "../utils/redirect";

export function PublicOnlyRoute() {
  const { user, loading } = useAuth();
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

  if (user) {
    return <Navigate to={resolveRedirectTarget(location.state)} replace />;
  }

  return <Outlet />;
}
