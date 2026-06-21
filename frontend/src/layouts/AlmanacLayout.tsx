import { AnimatedNumber } from "../components/ui/AnimatedNumber";
import { ProviderIcon } from "../components/ui/ProviderIcon";
import { useI18n } from "../i18n/I18nProvider";
import {
  chineseYear,
  doDont,
  fortuneWord,
  LayoutProps,
  localizedSummary,
  pick,
  statusVerdict,
  topCard,
} from "./shared";
import "./AlmanacLayout.css";

export function AlmanacLayout({ dash, onOpenMatch }: LayoutProps) {
  const { t, lang } = useI18n();
  const L = (en: string, zh: string) => pick(lang, en, zh);
  const h = dash.headline;
  const top = topCard(dash.cards, h.top_model_id);
  const dd = doDont(h.suggestion.action, lang);
  const spiking = dash.cards.filter((c) => c.status.includes("夯爆")).length;

  return (
    <div className="alm">
      <div className="alm-mast">
        <div className="alm-mast-l">
          <div className="alm-seal">历</div>
          <div>
            <div className="alm-title">{L("The LLM Almanac", "大 模 型 黄 历")}</div>
            <div className="alm-sub">{chineseYear(dash.date)} · LLM ALMANAC · {dash.date}</div>
          </div>
        </div>
        <div className="alm-mast-r">
          <div className="alm-duty">{L("On duty today", "本日值守")}</div>
          <div className="alm-duty-name">{top.display_name}</div>
        </div>
      </div>

      <div className="alm-sheet">
        <div className="alm-hero">
          <div className="alm-dial">
            <div className="alm-dial-box">
              <div className="alm-fortune">{fortuneWord(h.overall_iq, lang)}</div>
              <div className="alm-fortune-lab">{L("today's model fortune", "今日模型运势")}</div>
            </div>
            <div className="alm-stats">
              <Row k={t("hero.overallIq")} v={<AnimatedNumber value={h.overall_iq} decimals={0} className="mono" />} hot />
              <Row k={L("Spiking", "智商夯爆")} v={`${spiking} ${L("models", "个模型")}`} />
              <Row k={L("Tasks", "评测题数")} v={`${top.total} ${L("tasks", "道")}`} />
              <Row k={L("Data", "数据")} v={dash.source === "live" ? t("header.live") : t("header.seed")} />
            </div>
          </div>

          <div className="alm-yiji">
            <div className="alm-col">
              <div className="alm-col-h"><span className="alm-badge yi">{t("hero.do")}</span> {L("AUSPICIOUS", "宜")}</div>
              <div className="alm-col-items">{dd.yi.map((x) => <div key={x}>{x}</div>)}</div>
            </div>
            <div className="alm-col ji">
              <div className="alm-col-h"><span className="alm-badge ji">{t("hero.avoid")}</span> {L("INAUSPICIOUS", "忌")}</div>
              <div className="alm-col-items">{dd.ji.map((x) => <div key={x}>{x}</div>)}</div>
            </div>
          </div>
        </div>

        <div className="alm-summary">{localizedSummary(h.summary, lang)}</div>

        <div className="alm-rolls">
          <div className="alm-rolls-h">{L("Model Fortune Board", "列位模型 · 今日运势榜")}</div>
          <div className="alm-roll-grid">
            {dash.cards.map((c, i) => {
              const v = statusVerdict(c.status, "almanac", lang);
              const g = c.status.includes("夯爆") ? "g" : c.status.includes("低迷") ? "b" : "w";
              return (
                <div className="alm-roll" key={c.model_id}>
                  <div className="alm-roll-rank">{i + 1}</div>
                  <span className="alm-roll-ico"><ProviderIcon family={c.family} size={18} color={c.color} /></span>
                  <div className="alm-roll-name">{c.display_name}</div>
                  <div className={`alm-roll-verdict ${g}`}>{v}</div>
                  <div className="alm-roll-iq mono"><AnimatedNumber value={c.iq} decimals={0} /></div>
                </div>
              );
            })}
          </div>
        </div>

        <button className="alm-cta" onClick={onOpenMatch}>
          <span className="alm-cta-seal">签</span>
          <span>
            <b>{t("cta.findMatch")}</b>
            <em>{L("Cast a lot — read your affinity with the models today", "掷一卦，问你与诸模型今日之缘")}</em>
          </span>
        </button>
      </div>
    </div>
  );
}

function Row({ k, v, hot }: { k: string; v: React.ReactNode; hot?: boolean }) {
  return (
    <div className="alm-stat-row">
      <span>{k}</span>
      <span className={hot ? "hot" : ""}>{v}</span>
    </div>
  );
}
