import type { Zodiac } from "../types";
import "./ZodiacBadge.css";

const ELEMENT_COLOR: Record<string, string> = {
  Fire: "#c2410c",
  Earth: "#7a6a2f",
  Air: "#3a6ea5",
  Water: "#2f7d7d",
};

export function ZodiacBadge({ z, compact = false }: { z?: Zodiac | null; compact?: boolean }) {
  if (!z) return null;
  const color = ELEMENT_COLOR[z.element] ?? "var(--ink-soft)";
  return (
    <span className={`zbadge ${compact ? "compact" : ""}`} style={{ "--zc": color } as React.CSSProperties}>
      <span className="zsym">{z.symbol}</span>
      <span className="ztext">
        <span className="zsign">{z.sun_sign}</span>
        {!compact && (
          <span className="zmeta">
            {z.element}
            {z.chinese ? ` · ${z.chinese}` : ""}
            {z.life_path ? ` · LP${z.life_path}` : ""}
          </span>
        )}
      </span>
    </span>
  );
}
