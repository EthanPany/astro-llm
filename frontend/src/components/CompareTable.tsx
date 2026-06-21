import type { AlmanacCard } from "../types";
import { Reveal } from "./Reveal";
import "./CompareTable.css";

type Row = {
  label: string;
  en: string;
  get: (c: AlmanacCard) => string;
  best?: "max" | "min";
  num: (c: AlmanacCard) => number;
};

const ROWS: Row[] = [
  { label: "IQ 智商", en: "iq", get: (c) => c.iq.toFixed(1), best: "max", num: (c) => c.iq },
  { label: "通过数", en: "passed", get: (c) => `${c.pass_count}/${c.total}`, best: "max", num: (c) => c.pass_count },
  { label: "运势", en: "fortune", get: (c) => c.fortune_score.toFixed(0), best: "max", num: (c) => c.fortune_score },
  { label: "耗时", en: "latency", get: (c) => fmtMs(c.latency_ms_avg), best: "min", num: (c) => c.latency_ms_avg },
  { label: "总tokens", en: "tokens", get: (c) => fmtTok(c.tokens_total), best: "min", num: (c) => c.tokens_total },
  { label: "费用", en: "cost", get: (c) => `$${c.cost_usd.toFixed(4)}`, best: "min", num: (c) => c.cost_usd },
  { label: "星座", en: "zodiac", get: (c) => `${c.zodiac?.symbol ?? ""} ${c.zodiac?.sun_sign ?? ""}`, num: () => 0 },
];

export function CompareTable({ cards }: { cards: AlmanacCard[] }) {
  if (!cards.length) return null;
  const bestIds: Record<string, string> = {};
  for (const r of ROWS) {
    if (!r.best) continue;
    let best = cards[0];
    for (const c of cards) {
      if (c.total === 0) continue;
      if (r.best === "max" ? r.num(c) > r.num(best) : r.num(c) < r.num(best)) best = c;
    }
    bestIds[r.en] = best.model_id;
  }

  return (
    <section className="section">
      <div className="section-title">
        <h2 className="zh">固定评测对照表</h2>
        <span className="en">Fixed Benchmark · 18 deterministic tasks</span>
      </div>
      <Reveal className="card cmp-wrap">
        <table className="cmp">
          <thead>
            <tr>
              <th className="metric-head">项目 / Metric</th>
              {cards.map((c) => (
                <th key={c.model_id} style={{ color: c.color }}>
                  <span className="cmp-glyph">{c.glyph}</span>
                  <span className="cmp-mname">{c.display_name}</span>
                  {!c.available && <span className="cmp-sim">sim</span>}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {ROWS.map((r) => (
              <tr key={r.en}>
                <td className="metric-cell">
                  <span className="m-zh">{r.label}</span>
                </td>
                {cards.map((c) => {
                  const isBest = bestIds[r.en] === c.model_id;
                  return (
                    <td key={c.model_id} className={`mono ${isBest ? "best" : ""}`} style={isBest ? { color: c.color } : undefined}>
                      {r.get(c)}
                      {isBest && <span className="crown">★</span>}
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </Reveal>
      <p className="muted cmp-note">
        每日 IQ 固定用 18 道确定答案题（数学/逻辑/代码/指令）自动评分。★ 标注每项最佳。
        Daily IQ uses 18 deterministic auto-graded tasks; ★ marks the best per row.
      </p>
    </section>
  );
}

function fmtMs(ms: number): string {
  return ms >= 1000 ? `${(ms / 1000).toFixed(1)}s` : `${ms}ms`;
}
function fmtTok(t: number): string {
  return t >= 1000 ? `${(t / 1000).toFixed(1)}k` : `${t}`;
}
