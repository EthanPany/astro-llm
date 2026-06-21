import { createContext, useContext, useEffect, useMemo, useState } from "react";
import { en, StringKey, zh } from "./strings";

export interface Lang {
  code: string;
  label: string; // endonym
  rtl?: boolean;
}

// Display order in the picker. en + zh are authored in-code; the rest are loaded
// from ./locales/<code>.json (generated). Missing keys fall back to English.
export const LANGS: Lang[] = [
  { code: "en", label: "English" },
  { code: "zh", label: "中文" },
  { code: "zh-TW", label: "繁體中文" },
  { code: "ja", label: "日本語" },
  { code: "ko", label: "한국어" },
  { code: "es", label: "Español" },
  { code: "fr", label: "Français" },
  { code: "de", label: "Deutsch" },
  { code: "pt", label: "Português" },
  { code: "ru", label: "Русский" },
  { code: "hi", label: "हिन्दी" },
  { code: "ar", label: "العربية", rtl: true },
];

// eager-load every generated locale file (small JSONs)
const files = import.meta.glob("./locales/*.json", { eager: true }) as Record<
  string,
  { default: Record<string, string> }
>;
const loaded: Record<string, Record<string, string>> = {};
for (const [path, mod] of Object.entries(files)) {
  const code = path.replace("./locales/", "").replace(".json", "");
  loaded[code] = mod.default;
}

const DICTS: Record<string, Partial<Record<StringKey, string>>> = {
  en,
  zh,
  ...loaded,
};

interface I18nCtx {
  lang: string;
  setLang: (c: string) => void;
  t: (k: StringKey) => string;
  langs: Lang[];
  rtl: boolean;
}

const Ctx = createContext<I18nCtx>({
  lang: "en",
  setLang: () => {},
  t: (k) => en[k],
  langs: LANGS,
  rtl: false,
});

export function I18nProvider({ children }: { children: React.ReactNode }) {
  const [lang, setLangState] = useState<string>(() => {
    const saved = localStorage.getItem("astro-lang");
    if (saved) return saved;
    const nav = navigator.language;
    if (nav.startsWith("zh")) return nav.includes("TW") || nav.includes("HK") ? "zh-TW" : "zh";
    const base = nav.split("-")[0];
    return LANGS.some((l) => l.code === base) ? base : "en";
  });

  const rtl = LANGS.find((l) => l.code === lang)?.rtl ?? false;

  useEffect(() => {
    localStorage.setItem("astro-lang", lang);
    document.documentElement.lang = lang;
    document.documentElement.dir = rtl ? "rtl" : "ltr";
  }, [lang, rtl]);

  const t = useMemo(() => {
    const dict = DICTS[lang] || {};
    return (k: StringKey): string => dict[k] ?? en[k] ?? k;
  }, [lang]);

  return (
    <Ctx.Provider value={{ lang, setLang: setLangState, t, langs: LANGS, rtl }}>
      {children}
    </Ctx.Provider>
  );
}

export const useI18n = () => useContext(Ctx);
