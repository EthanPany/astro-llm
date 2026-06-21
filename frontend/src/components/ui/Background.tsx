import { useEffect, useRef } from "react";
import { useTheme } from "../../theme/ThemeProvider";
import { getTheme } from "../../theme/themes";
import "./Background.css";

function glowRGB(): [number, number, number] {
  const v = getComputedStyle(document.documentElement).getPropertyValue("--glow").trim();
  const parts = v.split(",").map((n) => parseInt(n, 10));
  return parts.length === 3 ? (parts as [number, number, number]) : [200, 200, 200];
}

export function Background() {
  const { theme } = useTheme();
  const kind = getTheme(theme).background;
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const usesCanvas = kind === "stars" || kind === "nebula";

  useEffect(() => {
    if (!usesCanvas) return;
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

    let raf = 0;
    let w = 0;
    let h = 0;
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    const resize = () => {
      w = canvas.clientWidth;
      h = canvas.clientHeight;
      canvas.width = w * dpr;
      canvas.height = h * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    };
    resize();
    window.addEventListener("resize", resize);
    const [r, g, b] = glowRGB();
    const rand = (a: number, z: number) => a + Math.random() * (z - a);

    type P = { x: number; y: number; vx: number; vy: number; s: number; tw: number };
    const count = kind === "nebula" ? 34 : 120;
    let pts: P[] = Array.from({ length: count }, () => ({
      x: rand(0, w),
      y: rand(0, h),
      vx: rand(-0.14, 0.14),
      vy: kind === "stars" ? rand(0.04, 0.3) : rand(-0.1, 0.1),
      s: kind === "nebula" ? rand(46, 130) : rand(0.6, 2.0),
      tw: rand(0, Math.PI * 2),
    }));

    let t = 0;
    const frame = () => {
      t += 0.016;
      ctx.clearRect(0, 0, w, h);
      for (const p of pts) {
        p.x += p.vx;
        p.y += p.vy;
        if (p.x < 0) p.x = w;
        if (p.x > w) p.x = 0;
        if (p.y < 0) p.y = h;
        if (p.y > h) p.y = 0;
      }
      if (kind === "nebula") {
        for (const p of pts) {
          const grad = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, p.s);
          const a = 0.06 + 0.04 * Math.sin(t * 0.6 + p.tw);
          grad.addColorStop(0, `rgba(${r},${g},${b},${a})`);
          grad.addColorStop(1, `rgba(${r},${g},${b},0)`);
          ctx.fillStyle = grad;
          ctx.beginPath();
          ctx.arc(p.x, p.y, p.s, 0, Math.PI * 2);
          ctx.fill();
        }
      } else {
        for (const p of pts) {
          const a = 0.4 + 0.6 * Math.abs(Math.sin(t * 1.4 + p.tw));
          ctx.fillStyle = `rgba(${r},${g},${b},${a})`;
          ctx.beginPath();
          ctx.arc(p.x, p.y, p.s, 0, Math.PI * 2);
          ctx.fill();
        }
      }
      raf = requestAnimationFrame(frame);
    };
    raf = requestAnimationFrame(frame);
    return () => {
      cancelAnimationFrame(raf);
      window.removeEventListener("resize", resize);
    };
  }, [kind, theme, usesCanvas]);

  return (
    <div className={`bg bg-${kind}`} aria-hidden>
      <div className="bg-grad" />
      {usesCanvas && <canvas ref={canvasRef} className="bg-canvas" />}
    </div>
  );
}
