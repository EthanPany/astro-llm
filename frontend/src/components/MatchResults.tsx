import type { MatchResponse } from "../types";
import { ZodiacBadge } from "./ZodiacBadge";
import "./MatchResults.css";

export function MatchResults({ result }: { result: MatchResponse }) {
  const best = result.results.find((r) => r.model_id === result.best_match) ?? result.results[0];
  if (!best) return null;
  const hasAstro = best.astro_score != null;

  return (
    <div className="match-results">
      <div className="soulmate" style={{ "--accent": best.color } as React.CSSProperties}>
        <div className="sm-label">你今日的 AI 灵魂伴侣 · TODAY'S MATCH</div>
        <div className="sm-main">
          <span className="sm-glyph">{best.glyph}</span>
          <div className="sm-info">
            <div className="sm-name">{best.display_name}</div>
            <ZodiacBadge z={best.zodiac} compact />
          </div>
          <div className="sm-score">
            <span className="tnum">{best.blended_score.toFixed(0)}</span>
            <span className="pct">%</span>
          </div>
        </div>
        {best.compat_note && <p className="sm-note">{best.compat_note}</p>}
      </div>

      <ul className="report-lines">
        {result.report.lines.map((l, i) => (
          <li key={i}>{l}</li>
        ))}
      </ul>

      <div className="match-ranks">
        {result.results.map((r) => (
          <div key={r.model_id} className="mr-row" style={{ "--accent": r.color } as React.CSSProperties}>
            <span className="mr-glyph">{r.glyph}</span>
            <span className="mr-name">{r.display_name}</span>
            <div className="mr-bar">
              <div className="mr-fill" style={{ width: `${r.blended_score}%` }} />
            </div>
            <span className="mr-pct mono">{r.blended_score.toFixed(0)}%</span>
            {hasAstro && (
              <span className="mr-split mono" title="价值 / 星象">
                价{r.value_score.toFixed(0)} · 缘{(r.astro_score ?? 0).toFixed(0)}
              </span>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
