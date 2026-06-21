import { useState } from "react";
import { api } from "../api";
import type { AlmanacCard, HumanAnswer, HarmonizeResult, ModelMatchRow } from "../types";
import "./HarmonizePanel.css";

interface Props {
  worst: ModelMatchRow | null;
  answers: HumanAnswer[];
  cards: AlmanacCard[];
}

export function HarmonizePanel({ worst, answers, cards }: Props) {
  const [result, setResult] = useState<HarmonizeResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  const [showPrompt, setShowPrompt] = useState(false);

  if (!worst) return null;
  const available = cards.find((c) => c.model_id === worst.model_id)?.available ?? false;

  const run = async () => {
    setLoading(true);
    setErr(null);
    setResult(null);
    try {
      setResult(await api.harmonize(worst.model_id, answers));
    } catch (e) {
      setErr(e instanceof Error ? e.message : String(e));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="harmonize" style={{ "--accent": worst.color } as React.CSSProperties}>
      <div className="hz-head">
        <div>
          <div className="hz-kicker">调和 · HARMONIZE LOOP</div>
          <p className="hz-desc">
            把你的口味注入最不合拍的 <strong>{worst.display_name}</strong> 的系统提示，
            然后在它<em>没见过</em>的题上重测 —— 涨分才算真懂你，而非记忆。
          </p>
        </div>
        <button className="btn small" onClick={run} disabled={loading || !available}>
          {loading ? "调和中…" : available ? "▶ 运行调和" : "需要 API key"}
        </button>
      </div>

      {err && <p className="hz-err">⚠ {err}</p>}

      {result && (
        <div className="hz-result">
          <div className="hz-bars">
            <BeforeAfter label="调和前 BEFORE" value={result.before} accent="var(--ink-faint)" />
            <span className="hz-arrow">→</span>
            <BeforeAfter label="调和后 AFTER" value={result.after} accent="var(--accent)" />
            <div className={`hz-delta ${result.delta >= 0 ? "up" : "down"}`}>
              {result.delta >= 0 ? "+" : ""}
              {result.delta.toFixed(1)}
            </div>
          </div>
          <p className="hz-note muted">
            held-out 测试题: {result.holdout_n} · {result.note}
          </p>
          <button className="hz-toggle" onClick={() => setShowPrompt((s) => !s)}>
            {showPrompt ? "▾ 隐藏注入的提示" : "▸ 查看注入的系统提示"}
          </button>
          {showPrompt && <pre className="hz-prompt">{result.injected_prompt}</pre>}
        </div>
      )}
    </div>
  );
}

function BeforeAfter({ label, value, accent }: { label: string; value: number; accent: string }) {
  return (
    <div className="ba">
      <span className="ba-label">{label}</span>
      <div className="ba-circle" style={{ "--c": accent } as React.CSSProperties}>
        <span className="tnum">{value.toFixed(0)}</span>
      </div>
    </div>
  );
}
