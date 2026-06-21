import { gsap } from "gsap";

const reduced =
  typeof window !== "undefined" &&
  window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;

export function countUp(
  el: HTMLElement,
  to: number,
  opts: { duration?: number; decimals?: number; prefix?: string; suffix?: string } = {},
): void {
  const { duration = 1.1, decimals = 0, prefix = "", suffix = "" } = opts;
  const render = (v: number) => {
    el.textContent = `${prefix}${v.toFixed(decimals)}${suffix}`;
  };
  if (reduced) {
    render(to);
    return;
  }
  const obj = { v: 0 };
  gsap.to(obj, {
    v: to,
    duration,
    ease: "power2.out",
    onUpdate: () => render(obj.v),
  });
}

export function revealUp(
  el: Element,
  opts: { y?: number; duration?: number; delay?: number } = {},
): void {
  const { y = 20, duration = 0.7, delay = 0 } = opts;
  if (reduced) return;
  gsap.from(el, { autoAlpha: 0, y, duration, delay, ease: "power3.out" });
}

export function staggerIn(
  els: Element[] | NodeListOf<Element>,
  opts: { y?: number; stagger?: number } = {},
): void {
  const { y = 18, stagger = 0.07 } = opts;
  if (reduced) return;
  gsap.from(els, { autoAlpha: 0, y, duration: 0.6, ease: "power3.out", stagger });
}

export { gsap };
