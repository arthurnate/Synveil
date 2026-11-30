import type {
  Repository,
  Audit,
  AuditMode,
  ChatRequest,
  ChatResponse,
} from "@/types/api";


const API_URL =
  process.env.NEXT_PUBLIC_API_URL ||
  "http://localhost:8000/api/v1";

async function apiRequest<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const response = await fetch(`${API_URL}${endpoint}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
    },
  });

  if (!response.ok) {
    const error = await response.json().catch(() => null);

    throw new Error(
      typeof error?.detail === "string"
        ? error.detail
        : `Request failed (${response.status})`
    );
  }

  return response.json();
}

export const api = {
  ingestRepository: (url: string) =>
    apiRequest<Repository>("/repositories/ingest", {
      method: "POST",
      body: JSON.stringify({ url }),
    }),

  getRepositories: () =>
    apiRequest<Repository[]>("/repositories"),

  getRepository: (repositoryId: string) =>
    apiRequest<Repository>(
      `/repositories/details?repository_id=${encodeURIComponent(repositoryId)}`
    ),

    startAudit: (
    repositoryId: string,
    objective: string,
    auditMode: AuditMode = "custom"
  ) =>
    apiRequest<Audit>("/audits/start", {
      method: "POST",
      body: JSON.stringify({
        repository_id: repositoryId,
        objective,
        audit_mode: auditMode,
      }),
    }),

  getAudit: (auditId: string) =>
    apiRequest<Audit>(`/audits/${encodeURIComponent(auditId)}`),

  getAuditEventsUrl: (auditId: string) =>
    `${API_URL}/audits/${encodeURIComponent(auditId)}/events`,

  chat: (
  request: ChatRequest,
  signal?: AbortSignal
) =>
  apiRequest<ChatResponse>("/chat", {
    method: "POST",
    body: JSON.stringify(request),
    signal,
  }),
};