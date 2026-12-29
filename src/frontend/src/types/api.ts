export type ApplicationStatus = "applied" | "interview" | "offer" | "rejected";

export type SkillLevel = "beginner" | "intermediate" | "advanced";

export interface User {
  id: number;
  email: string;
  full_name: string | null;
  created_at: string;
}

export interface RegisterInput {
  email: string;
  password: string;
  full_name?: string | null;
}

export interface LoginInput {
  email: string;
  password: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: "bearer";
  expires_in: number;
}

export interface Application {
  id: number;
  company: string;
  position: string;
  job_url: string | null;
  applied_at: string;
  notes: string | null;
  status: ApplicationStatus;
  interview_at?: string | null;
  created_at: string;
  updated_at: string;
}

export interface StatusHistoryEntry {
  id: number;
  /** Başvuru oluşturulurken yazılan ilk kayıtta boştur. */
  from_status: ApplicationStatus | null;
  to_status: ApplicationStatus;
  changed_at: string;
}

export interface ApplicationCreateInput {
  company: string;
  position: string;
  job_url?: string | null;
  applied_at: string;
  notes?: string | null;
}

export interface ApplicationUpdateInput {
  company?: string;
  position?: string;
  job_url?: string | null;
  applied_at?: string;
  notes?: string | null;
  interview_at?: string | null;
}

export interface Skill {
  id: number;
  name: string;
  level: SkillLevel | null;
  created_at: string;
}

export interface SkillCreateInput {
  name: string;
  level?: SkillLevel | null;
}

export interface AnalysisRequest {
  job_text: string;
  application_id?: number | null;
}

export interface AnalysisResponse {
  id: number;
  application_id: number | null;
  position: string | null;
  experience: string | null;
  required_skills: string[];
  preferred_skills: string[];
  match_score: number | null;
  matched_skills: string[];
  missing_skills: string[];
  created_at: string;
}

export interface JobListing {
  id: string;
  title: string;
  company: string | null;
  location: string | null;
  snippet: string;
  source: string | null;
  employment_type: string | null;
  link: string;
  updated_at: string | null;
}

export interface JobSearchResult {
  total: number;
  jobs: JobListing[];
}
