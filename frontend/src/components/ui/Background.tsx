import { useEffect, useRef } from "react";
import { useTheme } from "../../theme/ThemeProvider";
import { getTheme } from "../../theme/themes";
import "./Background.css";

// Reads the live --glow CSS triplet so particles always match the active theme.
function glowRGB(): [number, number, number] {
  const v = getComputedStyle(document.documentElement).getPropertyValue("--glow").trim();
  const parts = v.split(",").map((n) => parseInt(n, 10));
  return parts.length === 3 ? (parts as [number, number, number]) : [200, 200, 200];
}

export function Background() {
  const { theme } = useTheme();
  const kind = getTheme(theme).background;
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    // pure-CSS backgrounds (no canvas)
    if (kind === "dawn" || kind === "grain" || kind === "paper" || kind === "inkwash") return;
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

    type P = { x: number; y: number; vx: number; vy: number; s: number; tw: number };
    const rand = (a: number, z: number) => a + Math.random() * (z - a);

    let pts: P[] = [];
    const init = () => {
      const count = kind === "grid" ? 0 : kind === "nebula" ? 36 : kind === "jade" ? 64 : 110;
      pts = Array.from({ length: count }, () => ({
        x: rand(0, w),
        y: rand(0, h),
        vx: rand(-0.15, 0.15),
        vy:
          kind === "stars" ? rand(0.05, 0.35) : kind === "ember" ? rand(-0.6, -0.2) : rand(-0.12, 0.12),
        s: kind === "nebula" ? rand(40, 120) : rand(0.6, 2.0),
        tw: rand(0, Math.PI * 2),
      }));
    };
    init();

    let t = 0;
    const frame = () => {
      t += 0.016;
      ctx.clearRect(0, 0, w, h);

      if (kind === "grid") {
        ctx.strokeStyle = `rgba(${r},${g},${b},0.10)`;
        ctx.lineWidth = 1;
        const spacing = 46;
        const offset = (t * 18) % spacing;
        for (let x = -offset; x < w; x += spacing) {
          ctx.beginPath();
          ctx.moveTo(x, 0);
          ctx.lineTo(x, h);
          ctx.stroke();
        }
        for (let y = -offset; y < h; y += spacing) {
          ctx.beginPath();
          ctx.moveTo(0, y);
          ctx.lineTo(w, y);
          ctx.stroke();
        }
        // scanline
        const sy = (t * 90) % (h + 200) - 100;
        const grad = ctx.createLinearGradient(0, sy - 80, 0, sy + 80);
        grad.addColorStop(0, `rgba(${r},${g},${b},0)`);
        grad.addColorStop(0.5, `rgba(${r},${g},${b},0.10)`);
        grad.addColorStop(1, `rgba(${r},${g},${b},0)`);
        ctx.fillStyle = grad;
        ctx.fillRect(0, sy - 80, w, 160);
        raf = requestAnimationFrame(frame);
        return;
      }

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
        raf = requestAnimationFrame(frame);
        return;
      }

      if (kind === "jade") {
        // constellation network: lines between nearby points
        ctx.strokeStyle = `rgba(${r},${g},${b},0.12)`;
        ctx.lineWidth = 0.6;
        for (let i = 0; i < pts.length; i++) {
          for (let j = i + 1; j < pts.length; j++) {
            const dx = pts[i].x - pts[j].x;
            const dy = pts[i].y - pts[j].y;
            const d2 = dx * dx + dy * dy;
            if (d2 < 120 * 120) {
              ctx.globalAlpha = 1 - Math.sqrt(d2) / 120;
              ctx.beginPath();
              ctx.moveTo(pts[i].x, pts[i].y);
              ctx.lineTo(pts[j].x, pts[j].y);
              ctx.stroke();
            }
          }
        }
        ctx.globalAlpha = 1;
      }

      // stars / jade nodes
      for (const p of pts) {
        const a =
          kind === "stars" || kind === "ember" ? 0.4 + 0.6 * Math.abs(Math.sin(t * 1.4 + p.tw)) : 0.7;
        ctx.fillStyle = `rgba(${r},${g},${b},${a})`;
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.s, 0, Math.PI * 2);
        ctx.fill();
      }
      raf = requestAnimationFrame(frame);
    };
    raf = requestAnimationFrame(frame);
    return () => {
      cancelAnimationFrame(raf);
      window.removeEventListener("resize", resize);
    };
  }, [kind, theme]);

  const usesCanvas = ["stars", "nebula", "jade", "grid", "ember"].includes(kind);
  return (
    <div className={`bg bg-${kind}`} aria-hidden>
      <div className="bg-grad" />
      {usesCanvas && <canvas ref={canvasRef} className="bg-canvas" />}
      {kind === "dawn" && <div className="bg-rays" />}
    </div>
  );
}
