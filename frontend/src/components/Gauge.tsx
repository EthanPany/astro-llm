import { useEffect, useRef } from "react";
import { gsap } from "../lib/anim";

interface Props {
  value: number; // 0..max
  max?: number;
  size?: number;
  color?: string;
  label?: string;
}

/** Hand-drawn SVG semicircular gauge (no chart library). */
export function Gauge({ value, max = 150, size = 168, color = "#1a1712", label }: Props) {
  const arcRef = useRef<SVGPathElement>(null);
  const r = size / 2 - 14;
  const cx = size / 2;
  const cy = size / 2 + 6;
  const circumference = Math.PI * r; // half circle
  const pct = Math.max(0, Math.min(1, value / max));

  // semicircle path from 180deg to 0deg
  const arc = `M ${cx - r} ${cy} A ${r} ${r} 0 0 1 ${cx + r} ${cy}`;

  useEffect(() => {
    const el = arcRef.current;
    if (!el) return;
    gsap.fromTo(
      el,
      { strokeDashoffset: circumference },
      {
        strokeDashoffset: circumference * (1 - pct),
        duration: 1.3,
        ease: "power2.out",
      },
    );
  }, [pct, circumference]);

  return (
    <svg width={size} height={size / 2 + 26} viewBox={`0 0 ${size} ${size / 2 + 26}`} aria-hidden>
      <path d={arc} fill="none" stroke="var(--line)" strokeWidth={11} strokeLinecap="round" />
      {/* normal band 90-110 marker zone */}
      <path
        ref={arcRef}
        d={arc}
        fill="none"
        stroke={color}
        strokeWidth={11}
        strokeLinecap="round"
        strokeDasharray={circumference}
        strokeDashoffset={circumference}
      />
      <text x={cx} y={cy - 8} textAnchor="middle" className="tnum" fontSize={30} fill="var(--ink)" fontWeight={700}>
        {value.toFixed(0)}
      </text>
      {label && (
        <text x={cx} y={cy + 12} textAnchor="middle" fontSize={11} fill="var(--ink-faint)" letterSpacing="0.08em">
          {label}
        </text>
      )}
    </svg>
  );
}
