// Mirrors backend/app/schemas.py — keep in sync with ARCHITECTURE.md.

export interface Zodiac {
  sun_sign: string;
  element: string;
  symbol: string;
  chinese?: string | null;
  chinese_element?: string | null;
  life_path?: number | null;
}

export interface Suggestion {
  action: "speed_up" | "hold" | "conserve";
  text: string;
}

export interface AlmanacCard {
  model_id: string;
  display_name: string;
  provider: string;
  family: string;
  tier: string;
  color: string;
  glyph: string;
  iq: number;
  iq_delta: number;
  status: string;
  fortune_score: number;
  lucky: boolean;
  fortune_lines: string[];
  zodiac?: Zodiac | null;
  suggestion?: Suggestion | null;
  latency_ms_avg: number;
  tokens_total: number;
  cost_usd: number;
  pass_count: number;
  total: number;
  available: boolean;
}

export interface Headline {
  status: string;
  summary: string;
  top_model_id: string;
  suggestion: Suggestion;
  overall_iq: number;
}

export interface Trend {
  dates: string[];
  series: Record<string, number[]>;
}

export type DilemmaCategory = "cars" | "movies" | "fastfood" | "ethics" | "tech" | "lifestyle";

export interface Dilemma {
  id: string;
  category: DilemmaCategory;
  type: "ranking" | "verdict";
  title: string;
  prompt: string;
  options: string[];
  holdout: boolean;
}

export interface ModelVerdict {
  model_id: string;
  dilemma_id: string;
  type: "ranking" | "verdict";
  ranking?: string[] | null;
  choice?: string | null;
  confidence: number;
  reasoning: string;
  latency_ms: number;
  ok: boolean;
}

export interface DashboardPayload {
  date: string;
  generated_at: string;
  headline: Headline;
  cards: AlmanacCard[];
  trend: Trend;
  dilemmas: Dilemma[];
  verdicts: Record<string, Record<string, ModelVerdict>>;
  source: "seed" | "live";
}

export interface HumanAnswer {
  dilemma_id: string;
  ranking?: string[];
  choice?: string;
  confidence?: number;
}

export interface ModelMatchRow {
  model_id: string;
  display_name: string;
  family: string;
  color: string;
  glyph: string;
  value_score: number;
  astro_score?: number | null;
  blended_score: number;
  n: number;
  per_category: Record<string, number>;
  agreements: string[];
  disagreements: string[];
  zodiac?: Zodiac | null;
  compat_note?: string | null;
}

export interface MatchReport {
  headline: string;
  lines: string[];
}

export interface HQ {
  city: string;
  country: string;
  lat: number;
  lon: number;
}

export interface AstroProfile {
  name?: string | null;
  birth: { date: string; time: string; tz: string };
  hq?: HQ | null;
  zodiac: Zodiac;
  life_path: number;
  name_number?: number | null;
}

export interface MatchResponse {
  results: ModelMatchRow[];
  best_match: string;
  human_astro?: AstroProfile | null;
  report: MatchReport;
}

export interface HarmonizeResult {
  model_id: string;
  before: number;
  after: number;
  delta: number;
  injected_prompt: string;
  holdout_n: number;
  note: string;
}

export interface JudgeResponse {
  dilemma: Dilemma;
  verdicts: Record<string, ModelVerdict>;
}

export interface Birth {
  date: string;
  time?: string;
  tz?: string;
}

export interface MatchRequest {
  answers: HumanAnswer[];
  birth?: Birth;
  name?: string;
  location?: { city?: string; lat?: number; lon?: number };
}
