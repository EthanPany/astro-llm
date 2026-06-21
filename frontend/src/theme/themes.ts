// Five themes — each is a COMPLETELY DIFFERENT layout (its own React component
// under src/layouts), not just a recolor. The first four follow Ethan's design
// spec (Themes.dc.html); "aurora" is the original modern dashboard.

export type BackgroundKind = "grain" | "stars" | "paper" | "inkwash" | "nebula";

export interface ThemeDef {
  key: string;
  en: string;
  zh: string;
  layout: "almanac" | "oracle" | "court" | "ink" | "aurora";
  background: BackgroundKind;
  dark: boolean;
  vars: Record<string, string>;
}

const F_ALMANAC = {
  "--serif": "'Noto Serif SC', serif",
  "--sans": "'Noto Sans SC', system-ui, sans-serif",
  "--mono": "'JetBrains Mono', monospace",
  "--display": "'Ma Shan Zheng', 'Noto Serif SC', cursive",
};
const F_ORACLE = {
  "--serif": "'Cinzel', 'Noto Serif SC', serif",
  "--sans": "'Noto Sans SC', system-ui, sans-serif",
  "--mono": "'JetBrains Mono', monospace",
  "--display": "'Cinzel', serif",
};
const F_MONO = {
  "--serif": "'Noto Serif SC', serif",
  "--sans": "'JetBrains Mono', monospace",
  "--mono": "'JetBrains Mono', monospace",
  "--display": "'JetBrains Mono', monospace",
};
const F_INK = {
  "--serif": "'Noto Serif SC', serif",
  "--sans": "'Noto Sans SC', system-ui, sans-serif",
  "--mono": "'JetBrains Mono', monospace",
  "--display": "'Ma Shan Zheng', cursive",
};
const F_WEST = {
  "--serif": "'Fraunces', Georgia, serif",
  "--sans": "'Space Grotesk', system-ui, sans-serif",
  "--mono": "'Space Mono', monospace",
  "--display": "'Fraunces', serif",
};

export const THEMES: ThemeDef[] = [
  {
    key: "oracle", en: "Celestial Oracle", zh: "占星", layout: "oracle",
    background: "stars", dark: true,
    vars: {
      ...F_ORACLE,
      "--bg": "#0d1633", "--bg-2": "#070b1d", "--surface": "#16224a", "--surface-2": "#101a3c",
      "--ink": "#f0ead4", "--ink-soft": "#c7cfe6", "--ink-faint": "#9aa6c9",
      "--line": "#2a3866", "--line-strong": "#3a4d86",
      "--accent": "#d4af37", "--accent-2": "#7fa0ff",
      "--good": "#7fdca0", "--warn": "#e6c769", "--bad": "#e89595", "--glow": "212,175,55",
    },
  },
  {
    key: "almanac", en: "Classic Almanac", zh: "通勝", layout: "almanac",
    background: "grain", dark: false,
    vars: {
      ...F_ALMANAC,
      "--bg": "#ece2cb", "--bg-2": "#e2d5b8", "--surface": "#f4ead3", "--surface-2": "#f9f1de",
      "--ink": "#2a1f17", "--ink-soft": "#6b4a2e", "--ink-faint": "#9a8568",
      "--line": "#d8b88a", "--line-strong": "#c1272d",
      "--accent": "#c1272d", "--accent-2": "#0a7a3f",
      "--good": "#0a7a3f", "--warn": "#9a7b1e", "--bad": "#b32420", "--glow": "193,39,45",
    },
  },
  {
    key: "court", en: "Verdict Court", zh: "判決", layout: "court",
    background: "paper", dark: false,
    vars: {
      ...F_MONO,
      "--bg": "#e7e3d6", "--bg-2": "#ddd8c7", "--surface": "#f4f1e8", "--surface-2": "#faf8f1",
      "--ink": "#1a1a1a", "--ink-soft": "#3a362e", "--ink-faint": "#7a756a",
      "--line": "#cfc9b8", "--line-strong": "#1a1a1a",
      "--accent": "#c0392b", "--accent-2": "#1a6b3a",
      "--good": "#1a6b3a", "--warn": "#b8902a", "--bad": "#c0392b", "--glow": "192,57,43",
    },
  },
  {
    key: "ink", en: "Zen Ink", zh: "水墨", layout: "ink",
    background: "inkwash", dark: false,
    vars: {
      ...F_INK,
      "--bg": "#efece3", "--bg-2": "#e6e2d6", "--surface": "#f5f4ee", "--surface-2": "#faf9f4",
      "--ink": "#26241f", "--ink-soft": "#6b675d", "--ink-faint": "#8c887d",
      "--line": "#ddd9cd", "--line-strong": "#c4bfae",
      "--accent": "#a8332a", "--accent-2": "#3a7a4a",
      "--good": "#3a7a4a", "--warn": "#9a8a3a", "--bad": "#a8332a", "--glow": "168,51,42",
    },
  },
  {
    key: "aurora", en: "Aurora", zh: "极光", layout: "aurora",
    background: "nebula", dark: true,
    vars: {
      ...F_WEST,
      "--bg": "#140b29", "--bg-2": "#0d0720", "--surface": "#1e1140", "--surface-2": "#180d34",
      "--ink": "#f3ecff", "--ink-soft": "#c2b3e8", "--ink-faint": "#8a79bd",
      "--line": "#33215e", "--line-strong": "#4a2f86",
      "--accent": "#c47bff", "--accent-2": "#ff7ad0",
      "--good": "#6ee0c0", "--warn": "#ffb86b", "--bad": "#ff6f9c", "--glow": "196,123,255",
    },
  },
];

export const THEME_KEYS = THEMES.map((t) => t.key);
export const DEFAULT_THEME = "almanac";

export function getTheme(key: string): ThemeDef {
  return THEMES.find((t) => t.key === key) ?? THEMES[0];
}

export function applyTheme(key: string): void {
  const theme = getTheme(key);
  const root = document.documentElement;
  for (const [k, v] of Object.entries(theme.vars)) root.style.setProperty(k, v);
  root.dataset.theme = key;
  root.dataset.dark = theme.dark ? "true" : "false";
}
