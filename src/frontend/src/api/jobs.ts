import { apiRequest } from "./client";
import type { JobSearchResult } from "../types/api";

export async function fetchJobSearchAvailability(): Promise<boolean> {
  const body = await apiRequest<{ available: boolean }>("/api/jobs/availability", {
    method: "GET",
  });
  return body.available === true;
}

export function searchJobs(keywords: string, location: string): Promise<JobSearchResult> {
  const params = new URLSearchParams({ keywords, location });
  return apiRequest<JobSearchResult>(`/api/jobs?${params}`, { method: "GET" });
}
