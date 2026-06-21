import type { AlmanacCard } from "../types";
import { CountUp } from "./CountUp";
import { ZodiacBadge } from "./ZodiacBadge";
import "./ModelCard.css";

function statusClass(status: string): string {
  if (status.includes("夯爆")) return "good";
  if (status.includes("低迷")) return "bad";
  return "warn";
}

const ACTION_LABEL: Record<string, string> = {
  speed_up: "宜速冲",
  hold: "宜稳健",
  conserve: "忌梭哈",
};

export function ModelCard({ c, rank }: { c: AlmanacCard; rank: number }) {
  const delta = c.iq_delta;
  const deltaStr = `${delta >= 0 ? "▲" : "▼"} ${Math.abs(delta).toFixed(1)}`;
  return (
    <article className="mcard" style={{ "--accent": c.color } as React.CSSProperties}>
      <div className="mcard-top">
        <span className="mcard-glyph">{c.glyph}</span>
        <div className="mcard-id">
          <div className="mcard-name">
            {c.display_name}
            {c.lucky && <span className="luck" title="今日吉">🍀</span>}
          </div>
          <div className="mcard-tags">
            <span className="tier">{c.tier}</span>
            <span className="fam mono">{c.family}</span>
            {!c.available && <span className="synth" title="No API key — simulated">sim</span>}
          </div>
        </div>
        <span className="mcard-rank mono">#{rank}</span>
      </div>

      <div className="mcard-iq">
        <div className="iqval">
          <CountUp value={c.iq} decimals={1} className="tnum" />
          <span className="iqunit">IQ</span>
        </div>
        <div className={`iqdelta ${delta >= 0 ? "up" : "down"}`}>{deltaStr}</div>
        <span className={`chip ${statusClass(c.status)} mcard-status`}>{c.status}</span>
      </div>

      <div className="fortune-bar" title={`运势 ${c.fortune_score}`}>
        <div className="fortune-fill" style={{ width: `${c.fortune_score}%` }} />
        <span className="fortune-label mono">运势 {c.fortune_score.toFixed(0)}</span>
      </div>

      <div className="mcard-zodiac">
        <ZodiacBadge z={c.zodiac} compact />
        <span className={`action-pill ${c.suggestion?.action ?? "hold"}`}>
          {ACTION_LABEL[c.suggestion?.action ?? "hold"]}
        </span>
      </div>

      <div className="mcard-stats">
        <Stat k="通过" v={`${c.pass_count}/${c.total}`} />
        <Stat k="耗时" v={fmtMs(c.latency_ms_avg)} />
        <Stat k="tokens" v={fmtTok(c.tokens_total)} />
        <Stat k="费用" v={`$${c.cost_usd.toFixed(4)}`} />
      </div>
    </article>
  );
}

function Stat({ k, v }: { k: string; v: string }) {
  return (
    <div className="stat">
      <span className="sk">{k}</span>
      <span className="sv mono">{v}</span>
    </div>
  );
}

function fmtMs(ms: number): string {
  return ms >= 1000 ? `${(ms / 1000).toFixed(1)}s` : `${ms}ms`;
}
function fmtTok(t: number): string {
  return t >= 1000 ? `${(t / 1000).toFixed(1)}k` : `${t}`;
}
