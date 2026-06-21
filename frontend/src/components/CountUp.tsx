import { useEffect, useRef } from "react";
import { countUp } from "../lib/anim";

interface Props {
  value: number;
  decimals?: number;
  prefix?: string;
  suffix?: string;
  className?: string;
  duration?: number;
}

/** Renders a number that animates from 0 to `value` once it enters the viewport. */
export function CountUp({ value, decimals = 0, prefix = "", suffix = "", className, duration }: Props) {
  const ref = useRef<HTMLSpanElement>(null);
  const inView = useRef(false);
  const animated = useRef<number | null>(null);

  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const run = () => {
      if (animated.current === value) return;
      animated.current = value;
      countUp(el, value, { decimals, prefix, suffix, duration });
    };
    // already on screen (e.g. value changed via live refresh) -> re-animate now
    if (inView.current) {
      run();
      return;
    }
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((e) => {
          if (e.isIntersecting) {
            inView.current = true;
            run();
            io.disconnect();
          }
        });
      },
      { threshold: 0.4 },
    );
    io.observe(el);
    return () => io.disconnect();
  }, [value, decimals, prefix, suffix, duration]);

  return (
    <span ref={ref} className={className}>
      {`${prefix}${value.toFixed(decimals)}${suffix}`}
    </span>
  );
}
