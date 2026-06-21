import { Sparkles } from "lucide-react";
import { AnimatedNumber } from "../components/ui/AnimatedNumber";
import { ProviderIcon } from "../components/ui/ProviderIcon";
import { useI18n } from "../i18n/I18nProvider";
import { chineseYear, iqGrade, LayoutProps, localizedSummary, pick, statusClass, topCard } from "./shared";
import "./OracleLayout.css";

export function OracleLayout({ dash, onOpenMatch }: LayoutProps) {
  const { t, lang } = useI18n();
  const L = (en: string, zh: string) => pick(lang, en, zh);
  const h = dash.headline;
  const top = topCard(dash.cards, h.top_model_id);

  return (
    <div className="ora">
      <div className="ora-mast">
        <div className="ora-mast-l">
          <svg viewBox="0 0 48 48" width="44" height="44" className="ora-sigil">
            <circle cx="24" cy="24" r="21" fill="none" stroke="currentColor" strokeWidth="1" />
            <circle cx="24" cy="24" r="15" fill="none" stroke="currentColor" strokeWidth=".6" opacity=".5" />
            <path d="M24 6c1.3 9 6.8 14.5 16 16-9.2 1.5-14.7 7-16 16-1.3-9-6.8-14.5-16-16C17.2 20.5 22.7 15 24 6Z" fill="currentColor" />
          </svg>
          <div>
            <div className="ora-title">CAELUM</div>
            <div className="ora-sub">MODEL HOROSCOPE · {chineseYear(dash.date)}</div>
          </div>
        </div>
        <div className="ora-mast-r">
          <div className="ora-asc-lab">ASCENDANT</div>
          <div className="ora-asc">{top.display_name} ☉</div>
        </div>
      </div>

      <div className="ora-body">
        <div className="ora-wheel-wrap">
          <div className="ora-wheel">
            <div className="ora-ring r1" />
            <div className="ora-ring r2" />
            <div className="ora-ring r3" />
            <span className="ora-node n-sun">☉</span>
            <span className="ora-node n-moon">☽</span>
            <span className="ora-node n-star">✦</span>
            <div className="ora-grade">
              <span className="ora-grade-v">{iqGrade(h.overall_iq)}</span>
              <span className="ora-grade-lab mono">{L("FORTUNE", "今日运势")} <AnimatedNumber value={h.overall_iq} decimals={0} /></span>
            </div>
          </div>
          <div className="ora-wheel-stats mono">
            <div><span>OVERALL IQ</span><span className="g"><AnimatedNumber value={h.overall_iq} decimals={1} /></span></div>
            <div><span>STAR OF DAY</span><span className="g">{top.display_name}</span></div>
            <div><span>READING</span><span className="g">{t(`action.${h.suggestion.action}` as never)}</span></div>
          </div>
        </div>

        <div className="ora-reading">
          <div className="ora-reading-lab">{L("CELESTIAL READING", "今日星象 · CELESTIAL READING")}</div>
          <div className="ora-reading-text">{localizedSummary(h.summary, lang)}</div>

          <div className="ora-const-lab">{L("MODELS AS STARS", "星宿 · MODELS AS STARS")}</div>
          <div className="ora-const">
            {dash.cards.map((c) => (
              <div className="ora-star-row" key={c.model_id}>
                <span className="ora-star-ico"><ProviderIcon family={c.family} size={20} color={c.color} /></span>
                <span className="ora-star-name">{c.display_name}</span>
                <span className="ora-star-sign">{c.zodiac?.symbol} {c.zodiac?.sun_sign}</span>
                <span className={`ora-star-iq chip ${statusClass(c.status)}`}>
                  <AnimatedNumber value={c.iq} decimals={0} /> IQ
                </span>
                <span className="ora-star-bar"><span style={{ width: `${(c.iq / 150) * 100}%` }} /></span>
              </div>
            ))}
          </div>

          <button className="ora-cta" onClick={onOpenMatch}>
            <Sparkles size={16} /> {t("cta.findMatch")} · {L("cast the chart", "排盘合婚")}
          </button>
        </div>
      </div>
    </div>
  );
}
