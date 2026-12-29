import { apiRequest } from "./client";
import type { LoginInput, RegisterInput, TokenResponse, User } from "../types/api";

export function registerUser(input: RegisterInput): Promise<User> {
  return apiRequest<User>("/api/auth/register", {
    method: "POST",
    body: input,
    skipAuth: true,
  });
}

export function loginUser(input: LoginInput): Promise<TokenResponse> {
  return apiRequest<TokenResponse>("/api/auth/login", {
    method: "POST",
    body: input,
    skipAuth: true,
  });
}

export function fetchCurrentUser(): Promise<User> {
  return apiRequest<User>("/api/auth/me", { method: "GET" });
}
