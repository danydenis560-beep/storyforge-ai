/**
 * Typed API client — the ONLY place the frontend talks to the backend
 * (boundary rule: docs/07 §3). Will be replaced by an OpenAPI-generated
 * client once the spec stabilizes (docs/06 §6).
 *
 * Token note: access token lives in memory only; persisting the refresh token
 * in localStorage is a dev convenience — production web uses httpOnly cookies
 * (docs/08 §3).
 */

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1";

export interface Problem {
  type: string;
  title: string;
  status: number;
  detail?: string;
  request_id?: string;
}

export class ApiError extends Error {
  constructor(public problem: Problem) {
    super(problem.title);
  }
}

let accessToken: string | null = null;

export function setAccessToken(token: string | null) {
  accessToken = token;
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(accessToken ? { Authorization: `Bearer ${accessToken}` } : {}),
      ...init.headers,
    },
  });
  if (!res.ok) {
    const problem: Problem = await res
      .json()
      .catch(() => ({ type: "about:blank", title: res.statusText, status: res.status }));
    throw new ApiError(problem);
  }
  return res.status === 204 ? (undefined as T) : res.json();
}

// ── Types (mirror storyforge/schemas) ────────────────────────────────────────
export interface TokenPair {
  access_token: string;
  refresh_token: string;
  expires_in: number;
}

export interface Project {
  id: string;
  title: string;
  description: string;
  genre: string;
  format: string;
  status: string;
  updated_at: string;
}

export interface JobEnqueued {
  job_id: string;
  status: string;
  kind: string;
  events_url: string;
}

export interface CompiledPrompt {
  shot_id?: string;
  shot_number?: number;
  platform: string;
  kind: string;
  content: string;
  params: Record<string, unknown>;
  warnings: string[];
}

export interface PlatformProfile {
  platform: string;
  display_name: string;
  modality: string;
  max_duration_s: number | null;
  supports_audio: boolean;
  supports_negative: boolean;
}

// ── Calls ────────────────────────────────────────────────────────────────────
export const api = {
  register: (email: string, password: string, display_name: string) =>
    request<TokenPair>("/auth/register", {
      method: "POST",
      body: JSON.stringify({ email, password, display_name }),
    }),

  login: (email: string, password: string) =>
    request<TokenPair>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    }),

  listProjects: () => request<Project[]>("/projects"),

  createProject: (p: { title: string; description?: string; genre?: string; format?: string }) =>
    request<Project>("/projects", { method: "POST", body: JSON.stringify(p) }),

  generateStory: (
    projectId: string,
    input: { idea: string; genre?: string; format?: string; episodes?: number; tone?: string },
  ) =>
    request<JobEnqueued>(`/projects/${projectId}/stories/generate`, {
      method: "POST",
      body: JSON.stringify(input),
    }),

  compileScene: (sceneId: string, platforms: string[]) =>
    request<{ scene_id: string; results: CompiledPrompt[] }>(
      `/scenes/${sceneId}/prompts/compile`,
      { method: "POST", body: JSON.stringify({ platforms }) },
    ),

  platforms: () => request<PlatformProfile[]>("/promptir/platforms"),

  /** Subscribe to job progress (SSE). Returns the EventSource — caller closes it. */
  jobEvents(jobId: string, handlers: {
    onProgress?: (d: { progress: number; stage: string }) => void;
    onDone?: (d: { status: string; output: Record<string, unknown> }) => void;
    onError?: (d: { error?: string }) => void;
  }): EventSource {
    const es = new EventSource(`${API_URL}/jobs/${jobId}/events`);
    es.addEventListener("progress", (e) => handlers.onProgress?.(JSON.parse(e.data)));
    es.addEventListener("done", (e) => {
      handlers.onDone?.(JSON.parse(e.data));
      es.close();
    });
    es.addEventListener("error", (e) => {
      if (e instanceof MessageEvent && e.data) handlers.onError?.(JSON.parse(e.data));
      es.close();
    });
    return es;
  },
};
