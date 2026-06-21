import { Globe, Palette, Terminal, Table2 } from "lucide-react";
import { useTheme } from "../theme/ThemeProvider";
import { useI18n } from "../i18n/I18nProvider";
import { Dropdown } from "./ui/Dropdown";
import "./BottomBar.css";

export function BottomBar({ onMcp, onDetails }: { onMcp: () => void; onDetails: () => void }) {
  const { theme, setTheme, themes } = useTheme();
  const { t, lang, setLang, langs } = useI18n();

  const themeItems = themes.map((th) => ({
    value: th.key,
    label: `${th.zh} · ${th.en}`,
    swatch: th.vars["--accent"],
  }));
  const langItems = langs.map((l) => ({ value: l.code, label: l.label, sub: l.code }));

  return (
    <footer className="bottombar">
      <div className="bb-left muted">
        Astro-LLM · {t("honesty.title")} — {t("honesty.body").slice(0, 64)}…
      </div>
      <div className="bb-right">
        <button className="bb-link" onClick={onDetails}>
          <Table2 size={13} /> {t("footer.details")}
        </button>
        <button className="bb-link" onClick={onMcp}>
          <Terminal size={13} /> {t("footer.mcp")}
        </button>
        <Dropdown items={langItems} value={lang} onChange={setLang} icon={<Globe size={13} />} label={t("footer.language")} />
        <Dropdown items={themeItems} value={theme} onChange={setTheme} icon={<Palette size={13} />} label={t("footer.theme")} />
      </div>
    </footer>
  );
}
