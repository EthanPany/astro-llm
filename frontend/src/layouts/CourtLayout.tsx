import { RefreshCw, Scale } from "lucide-react";
import { AnimatedNumber } from "../components/ui/AnimatedNumber";
import { ProviderIcon } from "../components/ui/ProviderIcon";
import { useI18n } from "../i18n/I18nProvider";
import { LayoutProps, splitSummary, statusVerdict, topCard } from "./shared";
import "./CourtLayout.css";

export function CourtLayout({ dash, onRefresh, refreshing, onOpenMatch }: LayoutProps) {
  const { t } = useI18n();
  const h = dash.headline;
  const top = topCard(dash.cards, h.top_model_id);
  const { en, zh } = splitSummary(h.summary);
  const forN = dash.cards.filter((c) => c.status.includes("夯爆")).length;
  const agN = dash.cards.filter((c) => c.status.includes("低迷")).length;
  const hung = dash.cards.length - forN - agN;

  return (
    <div className="crt">
      <div className="crt-head">
        <div>
          <div className="crt-title">THE LLM DOCKET</div>
          <div className="crt-docket">DOCKET № JE-{dash.date.replace(/-/g, "")} · CAPABILITY DIVISION</div>
        </div>
        <div className="crt-head-r">
          <span className="crt-stamp">IN SESSION</span>
          <button className="crt-refresh" onClick={onRefresh} disabled={refreshing}>
            <RefreshCw size={11} className={refreshing ? "spin" : ""} /> {t("header.refresh")}
          </button>
        </div>
      </div>

      <div className="crt-case">
        <div className="crt-exhibit">
          <div className="crt-ex-lab">TODAY'S READING</div>
          <div className="crt-scale"><Scale size={40} /></div>
        </div>
        <div className="crt-q">
          <div className="crt-q-lab">FINDING OF THE PANEL</div>
          <div className="crt-q-text">{zh}</div>
          <div className="crt-q-en">{en}</div>
        </div>
        <div className="crt-split">
          <div className="crt-split-lab">PANEL SPLIT</div>
          <div className="crt-split-v">{forN} · {hung} · {agN}</div>
          <div className="crt-split-sub">FOR / HUNG / AGNST</div>
        </div>
      </div>

      <div className="crt-table">
        <div className="crt-tr crt-th">
          <div>JUSTICE</div>
          <div>TODAY'S IQ</div>
          <div>Δ</div>
          <div>RULING</div>
          <div>FORTUNE</div>
        </div>
        {dash.cards.map((c, i) => {
          const ruling = statusVerdict(c.status, "court");
          return (
            <div className={`crt-tr ${i % 2 ? "alt" : ""}`} key={c.model_id}>
              <div className="crt-justice">
                <ProviderIcon family={c.family} size={18} color={c.color} />
                <span>{c.display_name.toUpperCase()}, J.</span>
              </div>
              <div className="crt-iq mono"><AnimatedNumber value={c.iq} decimals={1} /></div>
              <div className={`crt-delta mono ${c.iq_delta >= 0 ? "up" : "down"}`}>
                {c.iq_delta >= 0 ? "+" : ""}{c.iq_delta.toFixed(1)}
              </div>
              <div className="crt-ruling">
                <span className={`crt-rule-tag ${ruling === "FOR" ? "for" : ruling === "AGNST" ? "ag" : "hung"}`}>{ruling}</span>
              </div>
              <div className="crt-fort">
                <span className="crt-fort-bar"><span style={{ width: `${c.fortune_score}%` }} /></span>
                <span className="mono">{c.fortune_score.toFixed(0)}</span>
              </div>
            </div>
          );
        })}
      </div>

      <div className="crt-ruling-foot">
        <div className="crt-foot-l">
          OPINION OF THE COURT → <b>{top.display_name.toUpperCase()}, J. WRITES FOR THE MAJORITY</b>
        </div>
        <button className="crt-cta" onClick={onOpenMatch}>CONVENE YOUR PANEL → {t("cta.findMatch").toUpperCase()}</button>
      </div>
    </div>
  );
}
