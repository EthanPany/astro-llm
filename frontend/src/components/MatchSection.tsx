import { useState } from "react";
import { api } from "../api";
import type { AlmanacCard, HumanAnswer, MatchRequest, MatchResponse } from "../types";
import { AstrologyInput, BirthForm, CITIES } from "./AstrologyInput";
import { HarmonizePanel } from "./HarmonizePanel";
import { MatchResults } from "./MatchResults";
import { Reveal } from "./Reveal";
import "./MatchSection.css";

interface Props {
  answers: Record<string, HumanAnswer>;
  totalDilemmas: number;
  cards: AlmanacCard[];
}

export function MatchSection({ answers, totalDilemmas, cards }: Props) {
  const [form, setForm] = useState<BirthForm>({ name: "", date: "", time: "12:00", city: "" });
  const [result, setResult] = useState<MatchResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState<string | null>(null);

  const answerList = Object.values(answers);
  const answered = answerList.length;

  const compute = async () => {
    setLoading(true);
    setErr(null);
    try {
      const body: MatchRequest = { answers: answerList };
      if (form.date) {
        body.birth = { date: form.date, time: form.time || "12:00" };
        if (form.name) body.name = form.name;
        const c = CITIES[form.city];
        if (c && (c.lat || c.lon)) body.location = { city: c.label, lat: c.lat, lon: c.lon };
      } else if (form.name) {
        body.name = form.name;
      }
      setResult(await api.match(body));
      requestAnimationFrame(() =>
        document.getElementById("match-out")?.scrollIntoView({ behavior: "smooth", block: "nearest" }),
      );
    } catch (e) {
      setErr(e instanceof Error ? e.message : String(e));
    } finally {
      setLoading(false);
    }
  };

  // harmonize the worst-aligned model that we can actually call live (has a key),
  // so the demo loop always runs; fall back to the absolute worst otherwise.
  const availableIds = new Set(cards.filter((c) => c.available).map((c) => c.model_id));
  const worst = result
    ? [...result.results].reverse().find((r) => availableIds.has(r.model_id)) ??
      result.results[result.results.length - 1]
    : null;

  return (
    <section className="section" id="match">
      <div className="section-title">
        <h2 className="zh">你的 AI 缘分</h2>
        <span className="en">Value × Astrology Match</span>
      </div>
      <Reveal className="match-card card">
        <div className="match-left">
          <AstrologyInput value={form} onChange={setForm} />
          <button className="btn match-btn" onClick={compute} disabled={loading || answered === 0}>
            {loading ? "推演中…" : "✶ 揭晓今日缘分"}
          </button>
          <div className="answered-meter">
            已答 {answered} / {totalDilemmas} 道
            {answered === 0 && <span className="hint"> · 上方先答题</span>}
          </div>
          {err && <p className="match-err">⚠ {err}</p>}
        </div>
        <div className="match-right" id="match-out">
          {result ? (
            <>
              <MatchResults result={result} />
              <HarmonizePanel worst={worst} answers={answerList} cards={cards} />
            </>
          ) : (
            <div className="match-empty">
              <span className="me-glyph">✶</span>
              <p>答完上面的问题，填入生日，揭晓哪个模型今日与你最合拍。</p>
              <p className="muted">Answer the dilemmas, add your birthday, and reveal your AI soulmate for today.</p>
            </div>
          )}
        </div>
      </Reveal>
    </section>
  );
}
