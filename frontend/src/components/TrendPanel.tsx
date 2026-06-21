import { useMemo } from "react";
import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { AlmanacCard, Trend } from "../types";
import { useI18n } from "../i18n/I18nProvider";
import "./TrendPanel.css";

const TOP_N = 5;

export function TrendPanel({ trend, cards }: { trend: Trend; cards: AlmanacCard[] }) {
  const { t } = useI18n();
  const top = useMemo(() => cards.filter((c) => trend.series[c.model_id]).slice(0, TOP_N), [cards, trend]);

  const data = useMemo(
    () =>
      trend.dates.map((d, i) => {
        const row: Record<string, number | string> = { date: d.slice(5) };
        for (const c of top) row[c.model_id] = trend.series[c.model_id]?.[i] ?? 0;
        return row;
      }),
    [trend, top],
  );

  return (
    <section className="panel trend-panel">
      <div className="panel-head">
        <span className="ttl">{t("trend.title")}</span>
        <span className="sub">{t("trend.sub")}</span>
      </div>
      <div className="trend-chart">
        <ResponsiveContainer width="100%" height={228}>
          <AreaChart data={data} margin={{ top: 6, right: 6, bottom: 0, left: -22 }}>
            <defs>
              {top.map((c) => (
                <linearGradient key={c.model_id} id={`g-${c.model_id}`} x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor={c.color} stopOpacity={0.34} />
                  <stop offset="100%" stopColor={c.color} stopOpacity={0} />
                </linearGradient>
              ))}
            </defs>
            <CartesianGrid stroke="var(--line)" strokeDasharray="2 5" vertical={false} />
            <XAxis dataKey="date" tick={{ fill: "var(--ink-faint)", fontSize: 10, fontFamily: "var(--mono)" }} axisLine={false} tickLine={false} />
            <YAxis domain={[0, 160]} ticks={[0, 50, 100, 150]} tick={{ fill: "var(--ink-faint)", fontSize: 10, fontFamily: "var(--mono)" }} axisLine={false} tickLine={false} />
            <Tooltip content={<TrendTooltip cards={top} />} />
            {top.map((c) => (
              <Area
                key={c.model_id}
                type="monotone"
                dataKey={c.model_id}
                stroke={c.color}
                strokeWidth={2}
                fill={`url(#g-${c.model_id})`}
                dot={false}
                activeDot={{ r: 4, strokeWidth: 0 }}
                animationDuration={900}
              />
            ))}
          </AreaChart>
        </ResponsiveContainer>
      </div>
      <div className="trend-legend">
        {top.map((c) => (
          <span key={c.model_id} className="tl-item">
            <span className="tl-dot" style={{ background: c.color }} />
            {c.display_name}
          </span>
        ))}
      </div>
    </section>
  );
}

function TrendTooltip({ active, payload, label, cards }: any) {
  if (!active || !payload?.length) return null;
  const name = (id: string) => cards.find((c: AlmanacCard) => c.model_id === id)?.display_name ?? id;
  return (
    <div className="trend-tip">
      <div className="tt-date mono">{label}</div>
      {[...payload].sort((a, b) => b.value - a.value).map((p) => (
        <div key={p.dataKey} className="tt-row">
          <span className="tt-dot" style={{ background: p.color }} />
          <span className="tt-name">{name(p.dataKey)}</span>
          <span className="tt-val mono">{Number(p.value).toFixed(1)}</span>
        </div>
      ))}
    </div>
  );
}
