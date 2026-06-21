import { ArrowDownRight, ArrowUpRight } from "lucide-react";
import type { AlmanacCard } from "../types";
import { useI18n } from "../i18n/I18nProvider";
import { AnimatedBar } from "./ui/AnimatedBar";
import { AnimatedNumber } from "./ui/AnimatedNumber";
import { ProviderIcon } from "./ui/ProviderIcon";
import { TiltCard } from "./ui/TiltCard";
import "./ModelCard.css";

function statusClass(s: string) {
  if (s.includes("夯爆")) return "good";
  if (s.includes("低迷")) return "bad";
  return "warn";
}

export function ModelCard({ c, rank }: { c: AlmanacCard; rank: number }) {
  const { t } = useI18n();
  const up = c.iq_delta >= 0;
  return (
    <TiltCard className="mc" glow={hexToRgb(c.color)} style={{ "--mc": c.color } as React.CSSProperties}>
      <div className="mc-body">
        <div className="mc-top">
          <span className="mc-ico">
            <ProviderIcon family={c.family} size={20} color={c.color} />
          </span>
          <div className="mc-id">
            <div className="mc-name">{c.display_name}</div>
            <div className="mc-tier">
              {c.tier}
              {!c.available && <span className="mc-sim">{t("card.sim")}</span>}
            </div>
          </div>
          <span className="mc-rank mono">{rank}</span>
        </div>

        <div className="mc-iqrow">
          <div className="mc-iq">
            <AnimatedNumber value={c.iq} decimals={1} className="tnum mc-iqval" />
            <span className="mc-iqu">{t("card.iq")}</span>
          </div>
          <div className="mc-right">
            <span className={`mc-delta ${up ? "up" : "down"}`}>
              {up ? <ArrowUpRight size={13} /> : <ArrowDownRight size={13} />}
              {Math.abs(c.iq_delta).toFixed(1)}
            </span>
            <span className={`chip ${statusClass(c.status)}`}>{t(`status.${c.status}` as never)}</span>
          </div>
        </div>

        <div className="mc-fortune">
          <AnimatedBar pct={c.fortune_score} color={c.color} height={20} />
          <span className="mc-fortune-lab mono">
            {t("card.fortune")} {c.fortune_score.toFixed(0)}
          </span>
        </div>

        <div className="mc-foot">
          <span className="mc-zodiac" title={c.zodiac?.element}>
            <span className="mc-zsym">{c.zodiac?.symbol}</span>
            {c.zodiac?.sun_sign}
          </span>
          {c.suggestion && (
            <span className={`mc-action ${c.suggestion.action}`}>
              {t(`action.${c.suggestion.action}` as never)}
            </span>
          )}
        </div>

        <div className="mc-stats mono">
          <span>{c.pass_count}/{c.total}</span>
          <span>{fmtMs(c.latency_ms_avg)}</span>
          <span>${c.cost_usd.toFixed(4)}</span>
        </div>
      </div>
    </TiltCard>
  );
}

function fmtMs(ms: number) {
  return ms >= 1000 ? `${(ms / 1000).toFixed(1)}s` : `${ms}ms`;
}
function hexToRgb(hex: string): string {
  const m = hex.replace("#", "");
  const n = parseInt(m.length === 3 ? m.split("").map((c) => c + c).join("") : m, 16);
  return `${(n >> 16) & 255},${(n >> 8) & 255},${n & 255}`;
}
