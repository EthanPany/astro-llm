import { useState } from "react";
import { api } from "../api";
import type { AlmanacCard, Dilemma, ModelVerdict } from "../types";
import "./CustomDilemma.css";

export function CustomDilemma({ cards }: { cards: AlmanacCard[] }) {
  const [prompt, setPrompt] = useState("Is it OK to text someone back three days later?");
  const [a, setA] = useState("Totally fine");
  const [b, setB] = useState("Rude");
  const [verdicts, setVerdicts] = useState<Record<string, ModelVerdict> | null>(null);
  const [judged, setJudged] = useState<Dilemma | null>(null);
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState<string | null>(null);

  const available = cards.filter((c) => c.available);
  const colorOf = (id: string) => cards.find((c) => c.model_id === id)?.color ?? "#888";
  const glyphOf = (id: string) => cards.find((c) => c.model_id === id)?.glyph ?? "•";
  const nameOf = (id: string) => cards.find((c) => c.model_id === id)?.display_name ?? id;

  const ask = async () => {
    if (!prompt.trim() || !a.trim() || !b.trim()) return;
    setLoading(true);
    setErr(null);
    setVerdicts(null);
    const dilemma: Dilemma = {
      id: "custom",
      category: "ethics",
      type: "verdict",
      title: prompt.slice(0, 48),
      prompt,
      options: [a, b],
      holdout: false,
    };
    try {
      const res = await api.judge(dilemma, available.map((c) => c.model_id));
      setVerdicts(res.verdicts);
      setJudged(dilemma);
    } catch (e) {
      setErr(e instanceof Error ? e.message : String(e));
    } finally {
      setLoading(false);
    }
  };

  const options = judged?.options ?? [a, b];

  return (
    <div className="custom-dilemma card">
      <div className="cd-head">
        <div>
          <div className="cd-kicker">出一道你的难题 · ASK THE PANEL LIVE</div>
          <p className="cd-desc muted">
            写一个二选一的难题，让所有在线模型当场表态。 Pose a two-way dilemma; every live model
            takes a side, right now.
          </p>
        </div>
      </div>

      <div className="cd-form">
        <input
          className="cd-prompt"
          value={prompt}
          onChange={(e) => setPrompt(e.target.value)}
          placeholder="Your dilemma…"
        />
        <div className="cd-opts">
          <input value={a} onChange={(e) => setA(e.target.value)} placeholder="Option A" />
          <span className="cd-vs">vs</span>
          <input value={b} onChange={(e) => setB(e.target.value)} placeholder="Option B" />
        </div>
        <button className="btn" onClick={ask} disabled={loading || available.length === 0}>
          {loading
            ? "评判中…"
            : available.length === 0
            ? "需要 API key"
            : `▶ 让 ${available.length} 个模型评判`}
        </button>
      </div>

      {err && <p className="cd-err">⚠ {err}</p>}

      {verdicts && (
        <div className="cd-results">
          {options.map((opt) => {
            const models = Object.values(verdicts).filter((v) => v.choice === opt);
            return (
              <div key={opt} className="cd-option">
                <div className="cd-opt-label">
                  {opt} <span className="cd-count mono">{models.length}</span>
                </div>
                <div className="cd-chips">
                  {models.map((v) => (
                    <span
                      key={v.model_id}
                      className="cd-chip"
                      style={{ background: colorOf(v.model_id) }}
                      title={`${nameOf(v.model_id)} · ${(v.confidence * 100).toFixed(0)}% · ${v.reasoning}`}
                    >
                      {glyphOf(v.model_id)} {nameOf(v.model_id)}
                    </span>
                  ))}
                  {models.length === 0 && <span className="cd-none muted">—</span>}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
