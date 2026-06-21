import { motion } from "framer-motion";

interface Props {
  pct: number; // 0..100
  color?: string;
  height?: number;
  label?: string;
  delay?: number;
}

/** A track + fill bar that grows from 0 to pct% when it enters the viewport. */
export function AnimatedBar({ pct, color = "var(--accent)", height = 8, label, delay = 0 }: Props) {
  const w = Math.max(0, Math.min(100, pct));
  return (
    <div className="abar" style={{ height }}>
      <motion.div
        className="abar-fill"
        style={{ background: color }}
        initial={{ width: 0 }}
        whileInView={{ width: `${w}%` }}
        viewport={{ once: true, amount: 0.3 }}
        transition={{ duration: 0.9, ease: [0.16, 1, 0.3, 1], delay }}
      />
      {label && <span className="abar-label">{label}</span>}
    </div>
  );
}
