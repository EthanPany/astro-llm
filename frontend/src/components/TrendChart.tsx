import { useEffect, useMemo, useRef, useState } from "react";
import type { AlmanacCard, Trend } from "../types";
import { gsap } from "../lib/anim";
import { Reveal } from "./Reveal";
import "./TrendChart.css";

const W = 920;
const H = 340;
const PAD = { l: 40, r: 18, t: 18, b: 34 };
const Y_MAX = 160;

export function TrendChart({ trend, cards }: { trend: Trend; cards: AlmanacCard[] }) {
  const byId = useMemo(() => Object.fromEntries(cards.map((c) => [c.model_id, c])), [cards]);
  const ids = useMemo(
    () => Object.keys(trend.series).filter((id) => byId[id]),
    [trend.series, byId],
  );
  // default: show the 6 strongest so the chart isn't a spaghetti plot
  const [hidden, setHidden] = useState<Set<string>>(() => new Set(ids.slice(6)));
  const svgRef = useRef<SVGSVGElement>(null);

  const dates = trend.dates;
  const n = dates.length;
  const xOf = (i: number) =>
    PAD.l + (i * (W - PAD.l - PAD.r)) / Math.max(1, n - 1);
  const yOf = (v: number) => PAD.t + (1 - v / Y_MAX) * (H - PAD.t - PAD.b);

  const linePath = (series: number[]) =>
    series.map((v, i) => `${i === 0 ? "M" : "L"} ${xOf(i).toFixed(1)} ${yOf(v).toFixed(1)}`).join(" ");

  useEffect(() => {
    const svg = svgRef.current;
    if (!svg) return;
    const paths = svg.querySelectorAll<SVGPathElement>("path.trend-line");
    paths.forEach((p) => {
      const len = p.getTotalLength();
      gsap.fromTo(
        p,
        { strokeDasharray: len, strokeDashoffset: len },
        { strokeDashoffset: 0, duration: 1.2, ease: "power2.out" },
      );
    });
  }, [hidden, ids.length]);

  const toggle = (id: string) =>
    setHidden((prev) => {
      const next = new Set(prev);
      next.has(id) ? next.delete(id) : next.add(id);
      return next;
    });

  const yTicks = [0, 40, 80, 120, 160];

  return (
    <section className="section">
      <div className="section-title">
        <h2 className="zh">智商走势 · 8 日</h2>
        <span className="en">IQ Trend (last 8 days)</span>
      </div>
      <Reveal className="card trend-card">
        <svg ref={svgRef} viewBox={`0 0 ${W} ${H}`} className="trend-svg" role="img" aria-label="IQ trend">
          {/* normal band 90-110 */}
          <rect
            x={PAD.l}
            y={yOf(110)}
            width={W - PAD.l - PAD.r}
            height={yOf(90) - yOf(110)}
            className="normal-band"
          />
          <text x={W - PAD.r} y={yOf(110) - 4} textAnchor="end" className="band-label">
            90–110 常态区
          </text>
          {/* y grid */}
          {yTicks.map((t) => (
            <g key={t}>
              <line x1={PAD.l} y1={yOf(t)} x2={W - PAD.r} y2={yOf(t)} className="grid" />
              <text x={PAD.l - 8} y={yOf(t) + 4} textAnchor="end" className="axis-label">
                {t}
              </text>
            </g>
          ))}
          {/* x labels */}
          {dates.map((d, i) => (
            <text key={d} x={xOf(i)} y={H - 10} textAnchor="middle" className="axis-label">
              {d.slice(5)}
            </text>
          ))}
          {/* lines */}
          {ids.map((id) =>
            hidden.has(id) ? null : (
              <g key={id}>
                <path
                  className="trend-line"
                  d={linePath(trend.series[id])}
                  fill="none"
                  stroke={byId[id].color}
                  strokeWidth={2.4}
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />
                {trend.series[id].map((v, i) => (
                  <circle key={i} cx={xOf(i)} cy={yOf(v)} r={i === n - 1 ? 4 : 2.4} fill={byId[id].color} />
                ))}
              </g>
            ),
          )}
        </svg>
        <div className="legend">
          {ids.map((id) => (
            <button
              key={id}
              className={`legend-chip ${hidden.has(id) ? "off" : ""}`}
              onClick={() => toggle(id)}
              aria-pressed={!hidden.has(id)}
              aria-label={`${byId[id].display_name} line ${hidden.has(id) ? "hidden" : "shown"}`}
              style={{ "--accent": byId[id].color } as React.CSSProperties}
            >
              <span className="swatch" />
              {byId[id].display_name}
            </button>
          ))}
        </div>
      </Reveal>
    </section>
  );
}
