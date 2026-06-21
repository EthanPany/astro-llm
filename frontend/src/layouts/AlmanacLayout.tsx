import { RefreshCw } from "lucide-react";
import { AnimatedNumber } from "../components/ui/AnimatedNumber";
import { ProviderIcon } from "../components/ui/ProviderIcon";
import { useI18n } from "../i18n/I18nProvider";
import {
  chineseYear,
  DO_DONT,
  fortuneWord,
  LayoutProps,
  splitSummary,
  statusVerdict,
  topCard,
} from "./shared";
import "./AlmanacLayout.css";

export function AlmanacLayout({ dash, onRefresh, refreshing, onOpenMatch }: LayoutProps) {
  const { t } = useI18n();
  const h = dash.headline;
  const top = topCard(dash.cards, h.top_model_id);
  const dd = DO_DONT[h.suggestion.action] ?? DO_DONT.hold;
  const spiking = dash.cards.filter((c) => c.status.includes("夯爆")).length;
  const { zh } = splitSummary(h.summary);

  return (
    <div className="alm">
      {/* masthead */}
      <div className="alm-mast">
        <div className="alm-mast-l">
          <div className="alm-seal">历</div>
          <div>
            <div className="alm-title">大 模 型 黄 历</div>
            <div className="alm-sub">{chineseYear(dash.date)} · LLM ALMANAC · {dash.date}</div>
          </div>
        </div>
        <div className="alm-mast-r">
          <div className="alm-duty">本日值守</div>
          <div className="alm-duty-name">{top.display_name}</div>
          <button className="alm-refresh" onClick={onRefresh} disabled={refreshing}>
            <RefreshCw size={12} className={refreshing ? "spin" : ""} /> {refreshing ? "巡检中" : "巡检"}
          </button>
        </div>
      </div>

      <div className="alm-sheet">
        {/* hero: dial + 宜忌 */}
        <div className="alm-hero">
          <div className="alm-dial">
            <div className="alm-dial-box">
              <div className="alm-fortune">{fortuneWord(h.overall_iq)}</div>
              <div className="alm-fortune-lab">今日模型运势</div>
            </div>
            <div className="alm-stats">
              <Row k="今日均智" v={<AnimatedNumber value={h.overall_iq} decimals={0} className="mono" />} hot />
              <Row k="智商夯爆" v={`${spiking} 个模型`} />
              <Row k="评测题数" v={`${top.total} 道`} />
              <Row k="数据" v={dash.source === "live" ? "实时" : "存档"} />
            </div>
          </div>

          <div className="alm-yiji">
            <div className="alm-col">
              <div className="alm-col-h"><span className="alm-badge yi">宜</span> AUSPICIOUS</div>
              <div className="alm-col-items">{dd.yi.map((x) => <div key={x}>{x}</div>)}</div>
            </div>
            <div className="alm-col ji">
              <div className="alm-col-h"><span className="alm-badge ji">忌</span> INAUSPICIOUS</div>
              <div className="alm-col-items">{dd.ji.map((x) => <div key={x}>{x}</div>)}</div>
            </div>
          </div>
        </div>

        <div className="alm-summary">{zh}</div>

        {/* model fortune rolls */}
        <div className="alm-rolls">
          <div className="alm-rolls-h">列位模型 · 今日运势榜</div>
          <div className="alm-roll-grid">
            {dash.cards.map((c, i) => {
              const v = statusVerdict(c.status, "almanac");
              return (
                <div className="alm-roll" key={c.model_id}>
                  <div className="alm-roll-rank">{i + 1}</div>
                  <span className="alm-roll-ico"><ProviderIcon family={c.family} size={18} color={c.color} /></span>
                  <div className="alm-roll-name">{c.display_name}</div>
                  <div className={`alm-roll-verdict ${v === "宜" ? "g" : v === "忌" ? "b" : "w"}`}>{v}</div>
                  <div className="alm-roll-iq mono"><AnimatedNumber value={c.iq} decimals={0} /></div>
                </div>
              );
            })}
          </div>
        </div>

        {/* cast-lot CTA */}
        <button className="alm-cta" onClick={onOpenMatch}>
          <span className="alm-cta-seal">签</span>
          <span>
            <b>{t("cta.findMatch")}</b>
            <em>掷一卦，问你与诸模型今日之缘</em>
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
