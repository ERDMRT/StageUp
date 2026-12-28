import { apiRequest } from "./client";
import type { AnalysisRequest, AnalysisResponse } from "../types/api";

export function createAnalysis(input: AnalysisRequest): Promise<AnalysisResponse> {
  return apiRequest<AnalysisResponse>("/api/analyses", {
    method: "POST",
    body: input,
  });
}
