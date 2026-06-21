import type { DashboardPayload } from "../types";
import "./Header.css";

function statusClass(status: string): string {
  if (status.includes("夯爆")) return "good";
  if (status.includes("低迷")) return "bad";
  if (status.includes("稳定")) return "warn";
  return "";
}

interface Props {
  dash: DashboardPayload;
  onRefresh: () => void;
  refreshing: boolean;
}

export function Header({ dash, onRefresh, refreshing }: Props) {
  const updated = new Date(dash.generated_at);
  const updatedStr = updated.toLocaleString(undefined, {
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
  return (
    <header className="masthead">
      <div className="masthead-row">
        <div className="brand">
          <span className="brand-glyph">✴</span>
          <div className="brand-text">
            <h1>
              大模型黄历 <span className="brand-en">Astro-LLM</span>
            </h1>
            <p className="brand-tag">
              今日模型运势 · 你的 AI 价值缘分 · 是否宜用 token —— the LLM almanac
            </p>
          </div>
        </div>
        <div className="masthead-meta">
          <span className={`chip ${statusClass(dash.headline.status)}`}>
            今日{dash.headline.status}
          </span>
          <span className="updated mono">{dash.date} · 更新 {updatedStr}</span>
          <span className={`source-pill ${dash.source}`}>{dash.source === "live" ? "LIVE" : "SEED"}</span>
          <button className="btn small ghost" onClick={onRefresh} disabled={refreshing}>
            {refreshing ? "运行中…" : "↻ 实时巡检"}
          </button>
        </div>
      </div>
    </header>
  );
}
