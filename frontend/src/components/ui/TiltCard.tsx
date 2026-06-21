import { motion, useMotionTemplate, useMotionValue, useSpring, useTransform } from "framer-motion";
import { useRef } from "react";
import "./TiltCard.css";

interface Props {
  children: React.ReactNode;
  className?: string;
  max?: number; // max tilt degrees
  glow?: string; // rgb triplet "r,g,b" for the spotlight
  style?: React.CSSProperties;
}

/** A card that tilts in 3D toward the cursor with a soft spotlight that tracks it. */
export function TiltCard({ children, className = "", max = 8, glow = "var(--glow)", style }: Props) {
  const ref = useRef<HTMLDivElement>(null);
  const px = useMotionValue(0.5);
  const py = useMotionValue(0.5);

  const rx = useSpring(useTransform(py, [0, 1], [max, -max]), { stiffness: 220, damping: 18 });
  const ry = useSpring(useTransform(px, [0, 1], [-max, max]), { stiffness: 220, damping: 18 });
  const sx = useTransform(px, (v) => `${v * 100}%`);
  const sy = useTransform(py, (v) => `${v * 100}%`);
  const spotlight = useMotionTemplate`radial-gradient(220px circle at ${sx} ${sy}, rgba(${glow},0.18), transparent 60%)`;

  const onMove = (e: React.MouseEvent) => {
    const el = ref.current;
    if (!el) return;
    const r = el.getBoundingClientRect();
    px.set((e.clientX - r.left) / r.width);
    py.set((e.clientY - r.top) / r.height);
  };
  const reset = () => {
    px.set(0.5);
    py.set(0.5);
  };

  return (
    <motion.div
      ref={ref}
      className={`tilt-card ${className}`}
      onMouseMove={onMove}
      onMouseLeave={reset}
      style={{ rotateX: rx, rotateY: ry, transformPerspective: 800, ...style }}
      whileHover={{ z: 8 }}
    >
      <motion.div className="tilt-spotlight" style={{ background: spotlight }} />
      <div className="tilt-inner">{children}</div>
    </motion.div>
  );
}
