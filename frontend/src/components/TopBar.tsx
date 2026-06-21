import { Sparkles } from "lucide-react";
import type { DashboardPayload } from "../types";
import { useI18n } from "../i18n/I18nProvider";
import "./TopBar.css";

function statusClass(s: string) {
  if (s.includes("夯爆")) return "good";
  if (s.includes("低迷")) return "bad";
  if (s.includes("稳定")) return "warn";
  return "";
}

export function TopBar({ dash }: { dash: DashboardPayload }) {
  const { t } = useI18n();
  const updated = new Date(dash.generated_at).toLocaleTimeString(undefined, {
    hour: "2-digit",
    minute: "2-digit",
  });
  return (
    <header className="topbar">
      <div className="tb-brand">
        <Sparkles className="tb-glyph" size={26} />
        <div className="tb-text">
          <div className="tb-title">
            {t("brand.sub")} <span className="tb-en">{t("brand.title")}</span>
          </div>
          <div className="tb-tag">{t("brand.tagline")}</div>
        </div>
      </div>
      <div className="tb-meta">
        <span className={`chip ${statusClass(dash.headline.status)}`}>
          {t(`status.${dash.headline.status}` as never)}
        </span>
        <span className={`tb-src ${dash.source}`}>{dash.source === "live" ? t("header.live") : t("header.seed")}</span>
        <span className="tb-upd mono" title={t("header.autoUpdate")}>
          {dash.date} · {t("header.updated")} {updated} · {t("header.autoUpdate")}
        </span>
      </div>
    </header>
  );
}
