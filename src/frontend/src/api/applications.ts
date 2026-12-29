import { apiRequest } from "./client";
import type {
  Application,
  ApplicationCreateInput,
  ApplicationStatus,
  ApplicationUpdateInput,
  StatusHistoryEntry,
} from "../types/api";

export function fetchApplications(): Promise<Application[]> {
  return apiRequest<Application[]>("/api/applications", { method: "GET" });
}

export function fetchApplication(id: number): Promise<Application> {
  return apiRequest<Application>(`/api/applications/${id}`, { method: "GET" });
}

/** Sonuçlanmamış başvuruların ileri tarihli mülakatları; en yakın önce. */
export function fetchUpcomingInterviews(): Promise<Application[]> {
  return apiRequest<Application[]>("/api/applications/upcoming", { method: "GET" });
}

export function fetchApplicationHistory(id: number): Promise<StatusHistoryEntry[]> {
  return apiRequest<StatusHistoryEntry[]>(`/api/applications/${id}/history`, { method: "GET" });
}

export function createApplication(input: ApplicationCreateInput): Promise<Application> {
  return apiRequest<Application>("/api/applications", {
    method: "POST",
    body: input,
  });
}

export function updateApplication(
  id: number,
  changes: ApplicationUpdateInput,
): Promise<Application> {
  return apiRequest<Application>(`/api/applications/${id}`, {
    method: "PATCH",
    body: changes,
  });
}

export function updateApplicationStatus(
  id: number,
  status: ApplicationStatus,
): Promise<Application> {
  return apiRequest<Application>(`/api/applications/${id}/status`, {
    method: "PATCH",
    body: { status },
  });
}

export function deleteApplication(id: number): Promise<void> {
  return apiRequest<void>(`/api/applications/${id}`, { method: "DELETE" });
}
