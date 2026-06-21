import { AnimatePresence, motion } from "framer-motion";
import { ArrowLeft, ArrowRight, Sparkles, Trophy, Wand2 } from "lucide-react";
import { useMemo, useState } from "react";
import {
  PolarAngleAxis,
  PolarGrid,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
} from "recharts";
import { api } from "../api";
import { useI18n } from "../i18n/I18nProvider";
import type { AlmanacCard, Dilemma, HumanAnswer, MatchRequest, MatchResponse, ModelVerdict } from "../types";
import { CITIES } from "./AstrologyInput";
import { HarmonizePanel } from "./HarmonizePanel";
import { Modal } from "./ui/Modal";
import { ProviderIcon } from "./ui/ProviderIcon";
import "./MatchOverlay.css";

interface Props {
  open: boolean;
  onClose: () => void;
  dilemmas: Dilemma[];
  verdicts: Record<string, Record<string, ModelVerdict>>;
  cards: AlmanacCard[];
}

const CAT_LABEL: Record<string, string> = {
  cars: "Cars", movies: "Movies", fastfood: "Food", ethics: "Ethics", tech: "Tech", lifestyle: "Life",
};

export function MatchOverlay({ open, onClose, dilemmas, verdicts, cards }: Props) {
  const { t } = useI18n();
  const [answers, setAnswers] = useState<Record<string, HumanAnswer>>({});
  const [form, setForm] = useState({ name: "", date: "", time: "12:00", city: "" });
  const [result, setResult] = useState<MatchResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [step, setStep] = useState(0);
  const [dir, setDir] = useState(1);

  const seeded = useMemo(() => {
    const a: Record<string, HumanAnswer> = {};
    for (const d of dilemmas) if (d.type === "ranking") a[d.id] = { dilemma_id: d.id, ranking: [...d.options] };
    return a;
  }, [dilemmas]);
  const allAnswers = { ...seeded, ...answers };
  const set = (a: HumanAnswer) => setAnswers((p) => ({ ...p, [a.dilemma_id]: a }));

  const total = dilemmas.length;
  const onChart = step >= total; // last step = optional astrology chart
  const go = (d: number) => {
    setDir(d);
    setStep((s) => Math.max(0, Math.min(total, s + d)));
  };

  const reveal = async () => {
    setLoading(true);
    try {
      const body: MatchRequest = { answers: Object.values(allAnswers) };
      if (form.date) {
        body.birth = { date: form.date, time: form.time || "12:00" };
        if (form.name) body.name = form.name;
        const c = CITIES[form.city];
        if (c && (c.lat || c.lon)) body.location = { city: c.label, lat: c.lat, lon: c.lon };
      } else if (form.name) body.name = form.name;
      setResult(await api.match(body));
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const reset = () => {
    setResult(null);
    setStep(0);
    setAnswers({});
  };

  const colorOf = (id: string) => cards.find((c) => c.model_id === id)?.color ?? "#888";
  const famOf = (id: string) => cards.find((c) => c.model_id === id)?.family ?? "";
  const current = dilemmas[step];

  return (
    <Modal open={open} onClose={onClose} size="xl" title={<span><Sparkles size={20} /> {result ? t("result.title") : t("quiz.title")}</span>}>
      {!result ? (
        <div className="quiz">
          {/* progress */}
          <div className="quiz-prog">
            <div className="quiz-prog-bar">
              <motion.div className="quiz-prog-fill" animate={{ width: `${(step / total) * 100}%` }} transition={{ duration: 0.4 }} />
            </div>
            <span className="quiz-prog-lab mono">
              {onChart ? t("quiz.chart") : `${step + 1} ${t("quiz.of")} ${total}`}
            </span>
          </div>

          <div className="quiz-stage">
            <AnimatePresence mode="wait" initial={false}>
              <motion.div
                key={step}
                initial={{ opacity: 0, x: dir * 40 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: dir * -40 }}
                transition={{ duration: 0.25 }}
                className="quiz-step"
              >
                {onChart ? (
                  <div className="quiz-chart-step">
                    <div className="qcs-icon">✦</div>
                    <h3 className="qcs-title">{t("quiz.chart")}</h3>
                    <p className="qcs-hint muted">{t("quiz.intro")}</p>
                    <div className="qcs-form">
                      <label><span>{t("quiz.name")}</span><input value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} placeholder="—" /></label>
                      <label><span>{t("quiz.birthday")}</span><input type="date" value={form.date} onChange={(e) => setForm({ ...form, date: e.target.value })} /></label>
                      <label><span>{t("quiz.time")}</span><input type="time" value={form.time} onChange={(e) => setForm({ ...form, time: e.target.value })} /></label>
                      <label><span>{t("quiz.place")}</span>
                        <select value={form.city} onChange={(e) => setForm({ ...form, city: e.target.value })}>
                          {Object.entries(CITIES).map(([k, c]) => <option key={k} value={k}>{c.label}</option>)}
                        </select>
                      </label>
                    </div>
                    <span className="qcs-opt muted">{t("quiz.skip")} ✦ optional</span>
                  </div>
                ) : current.type === "verdict" ? (
                  <div className="quiz-q">
                    <div className="quiz-q-cat">{CAT_LABEL[current.category] ?? current.category}</div>
                    <h3 className="quiz-q-prompt">{current.prompt}</h3>
                    <div className="quiz-q-opts">
                      {current.options.map((opt) => (
                        <button
                          key={opt}
                          className={`quiz-opt ${allAnswers[current.id]?.choice === opt ? "on" : ""}`}
                          onClick={() => {
                            set({ dilemma_id: current.id, choice: opt });
                            setTimeout(() => go(1), 240);
                          }}
                        >
                          {opt}
                        </button>
                      ))}
                    </div>
                  </div>
                ) : (
                  <div className="quiz-q">
                    <div className="quiz-q-cat">{CAT_LABEL[current.category] ?? current.category}</div>
                    <h3 className="quiz-q-prompt">{current.prompt}</h3>
                    <p className="quiz-q-sub muted">{t("quiz.yourRank")}</p>
                    <RankInput
                      order={allAnswers[current.id]?.ranking ?? current.options}
                      onChange={(r) => set({ dilemma_id: current.id, ranking: r })}
                    />
                  </div>
                )}
              </motion.div>
            </AnimatePresence>
          </div>

          <div className="quiz-nav">
            <button className="btn ghost small" onClick={() => go(-1)} disabled={step === 0}>
              <ArrowLeft size={14} /> {t("quiz.back")}
            </button>
            {onChart ? (
              <motion.button className="btn" onClick={reveal} disabled={loading} whileHover={{ scale: 1.03 }} whileTap={{ scale: 0.97 }}>
                <Wand2 size={16} /> {loading ? t("quiz.computing") : t("quiz.reveal")}
              </motion.button>
            ) : (
              <button className="btn" onClick={() => go(1)}>
                {t("quiz.next")} <ArrowRight size={14} />
              </button>
            )}
          </div>
        </div>
      ) : (
        <Result
          result={result}
          verdicts={verdicts}
          dilemmas={dilemmas}
          cards={cards}
          answers={Object.values(allAnswers)}
          colorOf={colorOf}
          famOf={famOf}
          onRetake={reset}
        />
      )}
    </Modal>
  );
}

function RankInput({ order, onChange }: { order: string[]; onChange: (r: string[]) => void }) {
  const move = (i: number, dir: -1 | 1) => {
    const next = [...order];
    const j = i + dir;
    if (j < 0 || j >= next.length) return;
    [next[i], next[j]] = [next[j], next[i]];
    onChange(next);
  };
  return (
    <ol className="qd-rank">
      {order.map((o, i) => (
        <li key={o}>
          <span className="qd-rn mono">{i + 1}</span>
          <span className="qd-ro">{o}</span>
          <span className="qd-rb">
            <button onClick={() => move(i, -1)} disabled={i === 0} aria-label="up">▲</button>
            <button onClick={() => move(i, 1)} disabled={i === order.length - 1} aria-label="down">▼</button>
          </span>
        </li>
      ))}
    </ol>
  );
}

function Result({ result, verdicts, dilemmas, cards, answers, colorOf, famOf, onRetake }: any) {
  const { t } = useI18n();
  const best = result.results.find((r: any) => r.model_id === result.best_match) ?? result.results[0];
  const top3 = result.results.slice(0, 3);
  const cats = Array.from(new Set(top3.flatMap((r: any) => Object.keys(r.per_category)))) as string[];
  const radar = cats.map((cat) => {
    const row: Record<string, number | string> = { cat: CAT_LABEL[cat] ?? cat };
    for (const r of top3) row[r.model_id] = r.per_category[cat] ?? 0;
    return row;
  });
  const verdictDilemmas = (dilemmas as Dilemma[]).filter((d) => d.type === "verdict").slice(0, 6);
  const availableIds = new Set(cards.filter((c: AlmanacCard) => c.available).map((c: AlmanacCard) => c.model_id));
  const worst = [...result.results].reverse().find((r: any) => availableIds.has(r.model_id)) ?? result.results[result.results.length - 1];

  return (
    <div className="result">
      <div className="result-top">
        <div className="soul" style={{ "--c": best.color } as React.CSSProperties}>
          <div className="soul-lab"><Trophy size={13} /> {t("result.soulmate")}</div>
          <div className="soul-row">
            <span className="soul-ico"><ProviderIcon family={famOf(best.model_id)} size={26} color={best.color} /></span>
            <div>
              <div className="soul-name">{best.display_name}</div>
              {best.zodiac && <div className="soul-z">{best.zodiac.symbol} {best.zodiac.sun_sign} · {best.zodiac.element}</div>}
            </div>
            <div className="soul-score"><span className="tnum">{best.blended_score.toFixed(0)}</span>%</div>
          </div>
          {best.compat_note && <div className="soul-note">{best.compat_note}</div>}
          <div className="soul-split">
            <span>{t("result.valueAlign")} <b>{best.value_score.toFixed(0)}%</b></span>
            {best.astro_score != null && <span>{t("result.astroAffinity")} <b>{best.astro_score.toFixed(0)}%</b></span>}
          </div>
        </div>

        <div className="radar">
          <div className="radar-lab mono">{t("result.radarTitle")}</div>
          <ResponsiveContainer width="100%" height={250}>
            <RadarChart data={radar} outerRadius="72%">
              <PolarGrid stroke="var(--line)" />
              <PolarAngleAxis dataKey="cat" tick={{ fill: "var(--ink-soft)", fontSize: 11 }} />
              {top3.map((r: any) => (
                <Radar key={r.model_id} dataKey={r.model_id} stroke={r.color} fill={r.color} fillOpacity={0.18} strokeWidth={2} animationDuration={800} />
              ))}
              <Tooltip />
            </RadarChart>
          </ResponsiveContainer>
          <div className="radar-legend">
            {top3.map((r: any) => (
              <span key={r.model_id}><span className="rl-dot" style={{ background: r.color }} />{r.display_name}</span>
            ))}
          </div>
        </div>
      </div>

      <div className="result-bars">
        {result.results.map((r: any) => (
          <div key={r.model_id} className="rb" style={{ "--c": r.color } as React.CSSProperties}>
            <span className="rb-ico"><ProviderIcon family={famOf(r.model_id)} size={15} color={r.color} /></span>
            <span className="rb-name">{r.display_name}</span>
            <div className="rb-track"><motion.div className="rb-fill" initial={{ width: 0 }} animate={{ width: `${r.blended_score}%` }} transition={{ duration: 0.8 }} /></div>
            <span className="rb-pct mono">{r.blended_score.toFixed(0)}%</span>
          </div>
        ))}
      </div>

      <div className="verdicts-reveal">
        <div className="vr-lab mono">{t("quiz.consensus")}</div>
        <div className="vr-grid">
          {verdictDilemmas.map((d) => {
            const vmap = verdicts[d.id] ?? {};
            return (
              <div key={d.id} className="vr-card">
                <div className="vr-prompt">{d.prompt}</div>
                {d.options.map((opt) => {
                  const models = Object.values(vmap).filter((v: any) => v.choice === opt) as ModelVerdict[];
                  return (
                    <div key={opt} className="vr-opt">
                      <span className="vr-opt-t">{opt}</span>
                      <span className="vr-chips">
                        {models.map((v) => (
                          <span key={v.model_id} className="vr-chip" title={v.reasoning} style={{ background: colorOf(v.model_id) }}>
                            <ProviderIcon family={famOf(v.model_id)} size={11} color="#fff" />
                          </span>
                        ))}
                      </span>
                    </div>
                  );
                })}
              </div>
            );
          })}
        </div>
      </div>

      <HarmonizePanel worst={worst} answers={answers} cards={cards} />

      <div className="result-foot">
        <button className="btn ghost small" onClick={onRetake}>{t("result.retake")}</button>
      </div>
    </div>
  );
}
