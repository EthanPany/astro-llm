import { createContext, useContext, useEffect, useState } from "react";
import { applyTheme, DEFAULT_THEME, THEMES } from "./themes";

interface ThemeCtx {
  theme: string;
  setTheme: (k: string) => void;
  themes: typeof THEMES;
}

const Ctx = createContext<ThemeCtx>({ theme: DEFAULT_THEME, setTheme: () => {}, themes: THEMES });

export function ThemeProvider({ children }: { children: React.ReactNode }) {
  const [theme, setThemeState] = useState<string>(() => {
    return localStorage.getItem("astro-theme") || DEFAULT_THEME;
  });

  useEffect(() => {
    applyTheme(theme);
    localStorage.setItem("astro-theme", theme);
  }, [theme]);

  return (
    <Ctx.Provider value={{ theme, setTheme: setThemeState, themes: THEMES }}>
      {children}
    </Ctx.Provider>
  );
}

export const useTheme = () => useContext(Ctx);
