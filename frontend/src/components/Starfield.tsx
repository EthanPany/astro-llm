import { useEffect, useRef } from "react";
import { gsap } from "../lib/anim";

// Deterministic pseudo-stars (no Math.random in render path) for a calm,
// twinkling constellation backdrop behind the hero.
const STARS = Array.from({ length: 46 }, (_, i) => {
  const a = (i * 9301 + 49297) % 233280;
  const b = (i * 49297 + 9301) % 233280;
  return {
    x: (a / 233280) * 100,
    y: (b / 233280) * 100,
    r: 0.6 + ((i * 7) % 5) * 0.35,
    d: ((i * 13) % 30) / 10,
  };
});

export function Starfield() {
  const ref = useRef<SVGSVGElement>(null);

  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const dots = el.querySelectorAll("circle");
    const tween = gsap.to(dots, {
      opacity: 0.9,
      duration: 1.6,
      ease: "sine.inOut",
      yoyo: true,
      repeat: -1,
      stagger: { each: 0.08, from: "random" },
    });
    return () => {
      tween.kill();
    };
  }, []);

  return (
    <svg ref={ref} className="starfield" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden>
      {STARS.map((s, i) => (
        <circle key={i} cx={s.x} cy={s.y} r={s.r} fill="currentColor" opacity={0.25} />
      ))}
    </svg>
  );
}
