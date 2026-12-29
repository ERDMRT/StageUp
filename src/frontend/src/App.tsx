import { Navigate, Route, Routes } from "react-router-dom";
import { AppLayout } from "./components/AppLayout";
import { ProtectedRoute } from "./components/ProtectedRoute";
import { PublicOnlyRoute } from "./components/PublicOnlyRoute";
import { ApplicationDetailPage } from "./pages/ApplicationDetailPage";
import { JobAnalysisPage } from "./pages/JobAnalysisPage";
import { JobSearchPage } from "./pages/JobSearchPage";
import { KanbanPage } from "./pages/KanbanPage";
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
          <Route path="/" element={<KanbanPage />} />
          <Route
            path="/applications/:id"
            element={<ApplicationDetailPage />}
          />
          <Route path="/analyses" element={<JobAnalysisPage />} />
          <Route path="/jobs" element={<JobSearchPage />} />
        </Route>
      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
