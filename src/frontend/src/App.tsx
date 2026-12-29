import { Navigate, Route, Routes } from "react-router-dom";
import { AppLayout } from "./components/AppLayout";
import { ProtectedRoute } from "./components/ProtectedRoute";
import { PublicOnlyRoute } from "./components/PublicOnlyRoute";
import { AnalysisPlaceholderPage } from "./pages/AnalysisPlaceholderPage";
import { ApplicationDetailPlaceholderPage } from "./pages/ApplicationDetailPlaceholderPage";
import { BoardPlaceholderPage } from "./pages/BoardPlaceholderPage";
import { JobSearchPage } from "./pages/JobSearchPage";
import { LoginPage } from "./pages/LoginPage";
import { RegisterPage } from "./pages/RegisterPage";

export function App() {
  return (
    <Routes>
      <Route element={<PublicOnlyRoute />}>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
      </Route>

      <Route element={<ProtectedRoute />}>
        <Route element={<AppLayout />}>
          <Route path="/" element={<BoardPlaceholderPage />} />
          <Route
            path="/applications/:id"
            element={<ApplicationDetailPlaceholderPage />}
          />
          <Route path="/analyses" element={<AnalysisPlaceholderPage />} />
          <Route path="/jobs" element={<JobSearchPage />} />
        </Route>
      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
