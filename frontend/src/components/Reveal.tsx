import { useEffect, useRef } from "react";
import { revealUp, staggerIn } from "../lib/anim";

interface Props {
  children: React.ReactNode;
  delay?: number;
  y?: number;
  stagger?: boolean;
  className?: string;
  as?: "div" | "section";
}

/** Reveals its content with a GSAP slide-up the first time it scrolls into view. */
export function Reveal({ children, delay = 0, y = 22, stagger = false, className, as = "div" }: Props) {
  const ref = useRef<HTMLDivElement>(null);
  const done = useRef(false);

  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((e) => {
          if (e.isIntersecting && !done.current) {
            done.current = true;
            if (stagger) {
              staggerIn(Array.from(el.children));
            } else {
              revealUp(el, { delay, y });
            }
            io.disconnect();
          }
        });
      },
      { threshold: 0.12 },
    );
    io.observe(el);
    return () => io.disconnect();
  }, [delay, y, stagger]);

  const Tag = as;
  return (
    <Tag ref={ref as never} className={className}>
      {children}
    </Tag>
  );
}
