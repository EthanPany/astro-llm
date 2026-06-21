import { AnimatedNumber } from "../components/ui/AnimatedNumber";
import { ProviderIcon } from "../components/ui/ProviderIcon";
import { useI18n } from "../i18n/I18nProvider";
import { inkWord, LayoutProps, localizedSummary, pick, statusVerdict, topCard } from "./shared";
import "./InkLayout.css";

export function InkLayout({ dash, onOpenMatch }: LayoutProps) {
  const { t, lang } = useI18n();
  const L = (en: string, zh: string) => pick(lang, en, zh);
  const h = dash.headline;
  const top = topCard(dash.cards, h.top_model_id);

  return (
    <div className="ink">
      <div className="ink-head">
        <div>
          <div className="ink-title">{L("Ink", "墨 评")}</div>
          <div className="ink-sub">INK · A QUIET BENCH FOR MODELS · {dash.date}</div>
        </div>
        <div className="ink-seal">印</div>
      </div>

      <div className="ink-body">
        <div className="ink-enso-col">
          <div className="ink-enso">
            <svg viewBox="0 0 200 200" width="220" height="220">
              <path d="M100 18 A82 82 0 1 1 64 28" fill="none" stroke="var(--ink)" strokeWidth="11" strokeLinecap="round" opacity=".9" />
            </svg>
            <div className="ink-enso-center">
              <div className="ink-word">{inkWord(h.overall_iq, lang)}</div>
              <div className="ink-num mono">{L("today", "今日")} · <AnimatedNumber value={h.overall_iq} decimals={0} /></div>
            </div>
          </div>
          <div className="ink-meta">
            <div><span>{L("Star of day", "本日之星")}</span><span>{top.display_name}</span></div>
            <div className="ink-rule" />
            <div><span>{L("Verdict", "断语")}</span><span>{t(`action.${h.suggestion.action}` as never)}</span></div>
            <div className="ink-rule" />
            <div><span>{L("Data", "数据")}</span><span>{dash.source === "live" ? t("header.live") : t("header.seed")}</span></div>
          </div>
        </div>

        <div className="ink-judge">
          <div className="ink-q-lab">{L("today's reading", "今日一问")}</div>
          <div className="ink-q">{localizedSummary(h.summary, lang)}</div>

          <div className="ink-rows">
            {dash.cards.map((c) => {
              const v = statusVerdict(c.status, "ink", lang);
              const g = c.status.includes("夯爆") ? "g" : c.status.includes("低迷") ? "b" : "w";
              return (
                <div className="ink-row" key={c.model_id}>
                  <span className="ink-row-ico"><ProviderIcon family={c.family} size={20} color="var(--ink)" /></span>
                  <span className="ink-row-name">{c.display_name}</span>
                  <span className={`ink-verdict ${g}`}>{v}</span>
                  <span className="ink-row-bar"><span style={{ width: `${c.fortune_score}%` }} /></span>
                  <span className="ink-row-iq mono"><AnimatedNumber value={c.iq} decimals={0} /></span>
                </div>
              );
            })}
          </div>

          <button className="ink-cta" onClick={onOpenMatch}>
            <span className="ink-cta-seal">缘</span> {t("cta.findMatch")} · {L("how deep is the bond?", "问君缘几何")}
          </button>
        </div>
      </div>
    </div>
  );
}
