import type {
  DashboardPayload,
  Dilemma,
  HarmonizeResult,
  JudgeResponse,
  MatchRequest,
  MatchResponse,
} from "./types";

// In dev, Vite proxies /api -> backend. In prod, FastAPI serves the SPA, so /api
// is same-origin. An explicit base can be injected at build time if needed.
const BASE = (import.meta.env.VITE_API_BASE as string | undefined) ?? "";

async function http<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!res.ok) {
    let detail = res.statusText;
    try {
      detail = (await res.json()).detail ?? detail;
    } catch {
      /* ignore */
    }
    throw new Error(`${res.status}: ${detail}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  dashboard: (live = false) =>
    http<DashboardPayload>(`/api/dashboard${live ? "?live=1" : ""}`),
  dilemmas: () => http<Dilemma[]>(`/api/dilemmas`),
  match: (body: MatchRequest) =>
    http<MatchResponse>(`/api/match`, { method: "POST", body: JSON.stringify(body) }),
  harmonize: (model_id: string, answers: MatchRequest["answers"]) =>
    http<HarmonizeResult>(`/api/harmonize`, {
      method: "POST",
      body: JSON.stringify({ model_id, answers }),
    }),
  judge: (dilemma: Dilemma, model_ids?: string[]) =>
    http<JudgeResponse>(`/api/judge`, {
      method: "POST",
      body: JSON.stringify({ dilemma, model_ids }),
    }),
};
