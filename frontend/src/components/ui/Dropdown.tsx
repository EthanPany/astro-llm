import { AnimatePresence, motion } from "framer-motion";
import { ChevronUp } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import "./Dropdown.css";

export interface DropItem {
  value: string;
  label: string;
  sub?: string;
  swatch?: string;
}

export function Dropdown({
  items,
  value,
  onChange,
  icon,
  label,
}: {
  items: DropItem[];
  value: string;
  onChange: (v: string) => void;
  icon?: React.ReactNode;
  label: string;
}) {
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);
  const current = items.find((i) => i.value === value);

  useEffect(() => {
    const onDoc = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false);
    };
    document.addEventListener("mousedown", onDoc);
    return () => document.removeEventListener("mousedown", onDoc);
  }, []);

  return (
    <div className="dd" ref={ref}>
      <button className="dd-trigger" onClick={() => setOpen((o) => !o)} aria-expanded={open} aria-label={label}>
        {icon}
        <span className="dd-cur">{current?.label ?? value}</span>
        <ChevronUp size={13} className={`dd-chev ${open ? "open" : ""}`} />
      </button>
      <AnimatePresence>
        {open && (
          <motion.ul
            className="dd-menu"
            initial={{ opacity: 0, y: 8, scale: 0.97 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 8, scale: 0.97 }}
            transition={{ duration: 0.16 }}
          >
            <li className="dd-head">{label}</li>
            {items.map((it) => (
              <li key={it.value}>
                <button
                  className={`dd-opt ${it.value === value ? "active" : ""}`}
                  onClick={() => {
                    onChange(it.value);
                    setOpen(false);
                  }}
                >
                  {it.swatch && <span className="dd-swatch" style={{ background: it.swatch }} />}
                  <span className="dd-opt-label">{it.label}</span>
                  {it.sub && <span className="dd-opt-sub">{it.sub}</span>}
                </button>
              </li>
            ))}
          </motion.ul>
        )}
      </AnimatePresence>
    </div>
  );
}
