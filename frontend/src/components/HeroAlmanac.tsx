import type { DashboardPayload } from "../types";
import { Gauge } from "./Gauge";
import { Starfield } from "./Starfield";
import { ZodiacBadge } from "./ZodiacBadge";
import "./HeroAlmanac.css";

const DO_DONT: Record<string, { yi: string[]; ji: string[]; stamp: string }> = {
  speed_up: {
    stamp: "宜 · 速冲",
    yi: ["大胆重构", "啃硬骨头", "梭哈难题", "多线程开工"],
    ji: ["畏首畏尾", "拖延决策"],
  },
  hold: {
    stamp: "宜 · 稳健",
    yi: ["常规迭代", "补测试", "写文档", "小步快跑"],
    ji: ["豪赌一把", "深夜上线"],
  },
  conserve: {
    stamp: "忌 · 梭哈",
    yi: ["反复核对", "留存额度", "人工复查", "明日再战"],
    ji: ["一把梭哈", "盲信首答", "force-push"],
  },
};

export function HeroAlmanac({ dash }: { dash: DashboardPayload }) {
  const h = dash.headline;
  const action = h.suggestion.action;
  const dd = DO_DONT[action] ?? DO_DONT.hold;
  const top = dash.cards.find((c) => c.model_id === h.top_model_id) ?? dash.cards[0];
  const lunarYear = chineseYear(dash.date);

  return (
    <div className="hero card" style={{ "--accent": top?.color ?? "var(--ink)" } as React.CSSProperties}>
      <div className="hero-stars">
        <Starfield />
      </div>

      <div className="hero-left">
        <div className="hero-kicker">
          <span className="dot" /> 今日运势 · TODAY'S READING
        </div>
        <div className="hero-date">
          <span className="lunar">{lunarYear}</span>
          <span className="greg mono">{dash.date}</span>
        </div>
        <h2 className="hero-summary">{splitSummary(h.summary).zh}</h2>
        <p className="hero-summary-en">{splitSummary(h.summary).en}</p>

        <div className="almanac-strip">
          <div className="yi">
            <span className="ylabel">宜 DO</span>
            <ul>
              {dd.yi.map((t) => (
                <li key={t}>{t}</li>
              ))}
            </ul>
          </div>
          <div className="divider" />
          <div className="ji">
            <span className="jlabel">忌 AVOID</span>
            <ul>
              {dd.ji.map((t) => (
                <li key={t}>{t}</li>
              ))}
            </ul>
          </div>
        </div>
      </div>

      <div className="hero-right">
        <div className="big-stamp">{dd.stamp}</div>
        <Gauge value={h.overall_iq} max={150} color={top?.color} label="今日均智 OVERALL IQ" />
        {top && (
          <div className="top-model">
            <div className="tm-head">
              <span className="tm-glyph" style={{ color: top.color }}>
                {top.glyph}
              </span>
              <div>
                <div className="tm-name">今日之星 · {top.display_name}</div>
                <ZodiacBadge z={top.zodiac} compact />
              </div>
            </div>
            <p className="tm-sugg">{h.suggestion.text}</p>
          </div>
        )}
      </div>
    </div>
  );
}

function splitSummary(s: string): { zh: string; en: string } {
  // summaries are "<chinese>。 <english>." — split on the first ideographic period
  const i = s.indexOf("。");
  if (i >= 0) return { zh: s.slice(0, i + 1).trim(), en: s.slice(i + 1).trim() };
  return { zh: s, en: "" };
}

function chineseYear(date: string): string {
  const y = parseInt(date.slice(0, 4), 10);
  const stems = ["庚", "辛", "壬", "癸", "甲", "乙", "丙", "丁", "戊", "己"];
  const animals = ["鼠", "牛", "虎", "兔", "龙", "蛇", "马", "羊", "猴", "鸡", "狗", "猪"];
  const branches = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"];
  const stem = stems[((y % 10) + 10) % 10];
  const bi = (((y - 2020) % 12) + 12) % 12;
  return `${stem}${branches[bi]}年 · 属${animals[bi]}`;
}
