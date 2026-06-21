// Themes. The FIRST FIVE match Ethan's design spec (Themes.dc.html): Classic
// Almanac, Celestial Oracle, Verdict Court, Zen Ink, Neon Oracle — each with its
// own palette, fonts and signature background. The rest are expanded variants,
// including the four celestial-animal themes (青龙/朱雀/白虎/玄武).

export type BackgroundKind =
  | "grain" | "stars" | "nebula" | "dawn" | "jade" | "grid" | "paper" | "inkwash" | "ember";

export interface ThemeDef {
  key: string;
  en: string;
  zh: string;
  background: BackgroundKind;
  dark: boolean;
  vars: Record<string, string>;
}

// font presets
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
const F_CJK = {
  "--serif": "'Noto Serif SC', serif",
  "--sans": "'Noto Sans SC', system-ui, sans-serif",
  "--mono": "'JetBrains Mono', monospace",
  "--display": "'Zhi Mang Xing', 'Ma Shan Zheng', cursive",
};

export const THEMES: ThemeDef[] = [
  // ---------- 1. 通勝 Classic Almanac ----------
  {
    key: "almanac", en: "Classic Almanac", zh: "通勝", background: "grain", dark: false,
    vars: {
      ...F_ALMANAC,
      "--bg": "#ece2cb", "--bg-2": "#e2d5b8", "--surface": "#f4ead3", "--surface-2": "#f9f1de",
      "--ink": "#2a1f17", "--ink-soft": "#6b4a2e", "--ink-faint": "#9a8568",
      "--line": "#d8b88a", "--line-strong": "#c1272d",
      "--accent": "#c1272d", "--accent-2": "#0a7a3f",
      "--good": "#0a7a3f", "--warn": "#9a7b1e", "--bad": "#b32420", "--glow": "193,39,45",
    },
  },
  // ---------- 2. Celestial Oracle 占星 ----------
  {
    key: "oracle", en: "Celestial Oracle", zh: "占星", background: "stars", dark: true,
    vars: {
      ...F_ORACLE,
      "--bg": "#0d1633", "--bg-2": "#070b1d", "--surface": "#16224a", "--surface-2": "#101a3c",
      "--ink": "#f0ead4", "--ink-soft": "#c7cfe6", "--ink-faint": "#9aa6c9",
      "--line": "#2a3866", "--line-strong": "#3a4d86",
      "--accent": "#d4af37", "--accent-2": "#7fa0ff",
      "--good": "#7fdca0", "--warn": "#e6c769", "--bad": "#e89595", "--glow": "212,175,55",
    },
  },
  // ---------- 3. Verdict Court 判決 ----------
  {
    key: "court", en: "Verdict Court", zh: "判決", background: "paper", dark: false,
    vars: {
      ...F_MONO,
      "--bg": "#e7e3d6", "--bg-2": "#ddd8c7", "--surface": "#f4f1e8", "--surface-2": "#faf8f1",
      "--ink": "#1a1a1a", "--ink-soft": "#3a362e", "--ink-faint": "#7a756a",
      "--line": "#cfc9b8", "--line-strong": "#1a1a1a",
      "--accent": "#c0392b", "--accent-2": "#1a6b3a",
      "--good": "#1a6b3a", "--warn": "#b8902a", "--bad": "#c0392b", "--glow": "192,57,43",
    },
  },
  // ---------- 4. 水墨 Zen Ink ----------
  {
    key: "ink", en: "Zen Ink", zh: "水墨", background: "inkwash", dark: false,
    vars: {
      ...F_INK,
      "--bg": "#efece3", "--bg-2": "#e6e2d6", "--surface": "#f5f4ee", "--surface-2": "#faf9f4",
      "--ink": "#26241f", "--ink-soft": "#6b675d", "--ink-faint": "#8c887d",
      "--line": "#ddd9cd", "--line-strong": "#c4bfae",
      "--accent": "#a8332a", "--accent-2": "#3a7a4a",
      "--good": "#3a7a4a", "--warn": "#9a8a3a", "--bad": "#a8332a", "--glow": "168,51,42",
    },
  },
  // ---------- 5. Neon Oracle 赛博签 ----------
  {
    key: "neon", en: "Neon Oracle", zh: "赛博签", background: "grid", dark: true,
    vars: {
      ...F_MONO,
      "--bg": "#07090e", "--bg-2": "#04060a", "--surface": "#0a0f15", "--surface-2": "#0b1118",
      "--ink": "#c8f7e4", "--ink-soft": "#6fae97", "--ink-faint": "#3a7a64",
      "--line": "#143b30", "--line-strong": "#1f7a5a",
      "--accent": "#39ffaa", "--accent-2": "#56e0ff",
      "--good": "#39ffaa", "--warn": "#ffd166", "--bad": "#ff6b8a", "--glow": "57,255,170",
    },
  },
  // ---------- 6. 紫微垣 Nebula ----------
  {
    key: "nebula", en: "Nebula", zh: "紫微垣", background: "nebula", dark: true,
    vars: {
      ...F_WEST,
      "--bg": "#140b29", "--bg-2": "#0d0720", "--surface": "#1e1140", "--surface-2": "#180d34",
      "--ink": "#f3ecff", "--ink-soft": "#c2b3e8", "--ink-faint": "#8a79bd",
      "--line": "#33215e", "--line-strong": "#4a2f86",
      "--accent": "#c47bff", "--accent-2": "#ff7ad0",
      "--good": "#6ee0c0", "--warn": "#ffb86b", "--bad": "#ff6f9c", "--glow": "196,123,255",
    },
  },
  // ---------- 7. 朝霞 Dawn ----------
  {
    key: "dawn", en: "Dawn", zh: "朝霞", background: "dawn", dark: false,
    vars: {
      ...F_WEST,
      "--bg": "#fff3ec", "--bg-2": "#ffe6dc", "--surface": "#fffaf6", "--surface-2": "#fff0e8",
      "--ink": "#3a1f1a", "--ink-soft": "#7d5347", "--ink-faint": "#b08574",
      "--line": "#f3d4c4", "--line-strong": "#e7b9a3",
      "--accent": "#e8612d", "--accent-2": "#f49ac1",
      "--good": "#2f9e6b", "--warn": "#dd8a2c", "--bad": "#d8513f", "--glow": "232,97,45",
    },
  },
  // ---------- 8. 青龙 Azure Dragon (East · Wood) ----------
  {
    key: "azure-dragon", en: "Azure Dragon", zh: "青龙", background: "jade", dark: true,
    vars: {
      ...F_CJK,
      "--bg": "#04140f", "--bg-2": "#020e0a", "--surface": "#0a2019", "--surface-2": "#081a14",
      "--ink": "#e7f7ee", "--ink-soft": "#93c4af", "--ink-faint": "#5d8a76",
      "--line": "#14392c", "--line-strong": "#d8b65a",
      "--accent": "#2fd08a", "--accent-2": "#d8b65a",
      "--good": "#3fe09a", "--warn": "#e0c063", "--bad": "#ef8d7a", "--glow": "47,208,138",
    },
  },
  // ---------- 9. 朱雀 Vermilion Bird (South · Fire) ----------
  {
    key: "vermilion-bird", en: "Vermilion Bird", zh: "朱雀", background: "ember", dark: true,
    vars: {
      ...F_CJK,
      "--bg": "#1a0707", "--bg-2": "#120404", "--surface": "#2a0d0b", "--surface-2": "#220a08",
      "--ink": "#ffe9df", "--ink-soft": "#e0a594", "--ink-faint": "#a86a5c",
      "--line": "#4a1a14", "--line-strong": "#ffb347",
      "--accent": "#ff5a3c", "--accent-2": "#ffb347",
      "--good": "#ffb347", "--warn": "#ff8c42", "--bad": "#ff5a3c", "--glow": "255,90,60",
    },
  },
  // ---------- 10. 白虎 White Tiger (West · Metal) ----------
  {
    key: "white-tiger", en: "White Tiger", zh: "白虎", background: "paper", dark: false,
    vars: {
      ...F_CJK,
      "--bg": "#eceef1", "--bg-2": "#e0e3e8", "--surface": "#f7f8fa", "--surface-2": "#eef0f3",
      "--ink": "#1c2128", "--ink-soft": "#4a525e", "--ink-faint": "#8a93a0",
      "--line": "#d2d7df", "--line-strong": "#9aa3b0",
      "--accent": "#5b6b7e", "--accent-2": "#b08d57",
      "--good": "#2f8f6b", "--warn": "#b08d57", "--bad": "#c0563b", "--glow": "176,141,87",
    },
  },
  // ---------- 11. 玄武 Black Tortoise (North · Water) ----------
  {
    key: "black-tortoise", en: "Black Tortoise", zh: "玄武", background: "stars", dark: true,
    vars: {
      ...F_CJK,
      "--bg": "#05070f", "--bg-2": "#03050a", "--surface": "#0a1020", "--surface-2": "#080c19",
      "--ink": "#e2ecff", "--ink-soft": "#9fb2d6", "--ink-faint": "#5f7099",
      "--line": "#16243f", "--line-strong": "#2a4068",
      "--accent": "#5aa0ff", "--accent-2": "#7fe8ff",
      "--good": "#5fd6c0", "--warn": "#e0c063", "--bad": "#ff7a9c", "--glow": "90,160,255",
    },
  },
  // ---------- 12. 古纸 Parchment ----------
  {
    key: "parchment", en: "Parchment", zh: "古纸", background: "grain", dark: false,
    vars: {
      ...F_WEST,
      "--bg": "#f4efe4", "--bg-2": "#ebe3d3", "--surface": "#fffdf8", "--surface-2": "#f7f1e6",
      "--ink": "#1a1712", "--ink-soft": "#5c5446", "--ink-faint": "#8c8372",
      "--line": "#ddd3bf", "--line-strong": "#c8bca3",
      "--accent": "#b8902f", "--accent-2": "#c2410c",
      "--good": "#2f7d52", "--warn": "#b5762a", "--bad": "#b23b3b", "--glow": "184,144,47",
    },
  },
];

export const THEME_KEYS = THEMES.map((t) => t.key);
export const DEFAULT_THEME = "oracle";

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
