import { apiRequest } from "./client";
import type { Skill, SkillCreateInput } from "../types/api";

export function fetchSkills(): Promise<Skill[]> {
  return apiRequest<Skill[]>("/api/skills", { method: "GET" });
}

export function createSkill(input: SkillCreateInput): Promise<Skill> {
  return apiRequest<Skill>("/api/skills", {
    method: "POST",
    body: input,
  });
}

export function deleteSkill(id: number): Promise<void> {
  return apiRequest<void>(`/api/skills/${id}`, { method: "DELETE" });
}
