import { useState } from "react";
import type { AlmanacCard, Dilemma, HumanAnswer, ModelVerdict } from "../types";
import { CustomDilemma } from "./CustomDilemma";
import { Reveal } from "./Reveal";
import "./JudgePanel.css";

interface Props {
  dilemmas: Dilemma[];
  verdicts: Record<string, Record<string, ModelVerdict>>;
  cards: AlmanacCard[];
  answers: Record<string, HumanAnswer>;
  onAnswer: (a: HumanAnswer) => void;
}

const CAT_LABEL: Record<string, string> = {
  cars: "车", movies: "影", fastfood: "食", ethics: "伦", tech: "技", lifestyle: "活",
};

export function JudgePanel({ dilemmas, verdicts, cards, answers, onAnswer }: Props) {
  const colorOf = (id: string) => cards.find((c) => c.model_id === id)?.color ?? "#888";
  const glyphOf = (id: string) => cards.find((c) => c.model_id === id)?.glyph ?? "•";
  const nameOf = (id: string) => cards.find((c) => c.model_id === id)?.display_name ?? id;

  return (
    <section className="section" id="judge">
      <div className="section-title">
        <h2 className="zh">Judge Everything · 谁最懂你</h2>
        <span className="en">Subjective Verdict Grid</span>
      </div>
      <p className="judge-intro muted">
        同一个问题，每个模型怎么选？回答下面的问题，看看哪个模型的口味和你最合。 Answer each — then
        compute which model shares your taste. (We measure how a model was <em>tuned to present
        itself</em>, not a hidden soul.)
      </p>
      <CustomDilemma cards={cards} />
      <Reveal stagger className="judge-grid">
        {dilemmas.map((d) => (
          <DilemmaCard
            key={d.id}
            d={d}
            verdicts={verdicts[d.id] ?? {}}
            answer={answers[d.id]}
            onAnswer={onAnswer}
            colorOf={colorOf}
            glyphOf={glyphOf}
            nameOf={nameOf}
            cat={CAT_LABEL[d.category] ?? d.category}
          />
        ))}
      </Reveal>
    </section>
  );
}

interface CardProps {
  d: Dilemma;
  verdicts: Record<string, ModelVerdict>;
  answer?: HumanAnswer;
  onAnswer: (a: HumanAnswer) => void;
  colorOf: (id: string) => string;
  glyphOf: (id: string) => string;
  nameOf: (id: string) => string;
  cat: string;
}

function DilemmaCard({ d, verdicts, answer, onAnswer, colorOf, glyphOf, nameOf, cat }: CardProps) {
  const [open, setOpen] = useState(false);

  if (d.type === "verdict") {
    return (
      <article className="dcard">
        <DHeader d={d} cat={cat} />
        <div className="verdict-options">
          {d.options.map((opt) => {
            const models = Object.values(verdicts).filter((v) => v.choice === opt);
            const picked = answer?.choice === opt;
            return (
              <div key={opt} className={`voption ${picked ? "picked" : ""}`}>
                <button
                  className="vbtn"
                  onClick={() => onAnswer({ dilemma_id: d.id, choice: opt })}
                  aria-pressed={picked}
                >
                  <span className="vradio" aria-hidden>{picked ? "●" : "○"}</span>
                  {opt}
                  <span className="vcount mono">{models.length}</span>
                </button>
                <div className="vmodels">
                  {models.map((v) => (
                    <span
                      key={v.model_id}
                      className="mglyph"
                      title={`${nameOf(v.model_id)} · ${(v.confidence * 100).toFixed(0)}% · ${v.reasoning}`}
                      style={{ background: colorOf(v.model_id) }}
                    >
                      {glyphOf(v.model_id)}
                    </span>
                  ))}
                </div>
              </div>
            );
          })}
        </div>
      </article>
    );
  }

  // ranking
  const order = answer?.ranking ?? d.options;
  const move = (i: number, dir: -1 | 1) => {
    const next = [...order];
    const j = i + dir;
    if (j < 0 || j >= next.length) return;
    [next[i], next[j]] = [next[j], next[i]];
    onAnswer({ dilemma_id: d.id, ranking: next });
  };
  const consensus = consensusRank(d.options, Object.values(verdicts));

  return (
    <article className="dcard">
      <DHeader d={d} cat={cat} />
      <div className="rank-cols">
        <div className="rank-you">
          <span className="rlabel">你的排序 · drag with ▲▼</span>
          <ol className="rlist">
            {order.map((opt, i) => (
              <li key={opt}>
                <span className="rnum mono">{i + 1}</span>
                <span className="ropt">{opt}</span>
                <span className="rbtns">
                  <button onClick={() => move(i, -1)} disabled={i === 0} aria-label="up">▲</button>
                  <button onClick={() => move(i, 1)} disabled={i === order.length - 1} aria-label="down">▼</button>
                </span>
              </li>
            ))}
          </ol>
        </div>
        <div className="rank-consensus">
          <button className="rlabel as-btn" onClick={() => setOpen((o) => !o)} aria-expanded={open}>
            模型共识 · consensus {open ? "▾" : "▸"}
          </button>
          <ol className="rlist consensus">
            {consensus.map((opt, i) => (
              <li key={opt}>
                <span className="rnum mono">{i + 1}</span>
                <span className="ropt">{opt}</span>
              </li>
            ))}
          </ol>
          {open && (
            <div className="per-model-rank">
              {Object.values(verdicts).map((v) => (
                <div key={v.model_id} className="pmr-row">
                  <span className="mglyph sm" style={{ background: colorOf(v.model_id) }} title={nameOf(v.model_id)}>
                    {glyphOf(v.model_id)}
                  </span>
                  <span className="pmr-seq mono">{(v.ranking ?? []).join(" › ")}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </article>
  );
}

function DHeader({ d, cat }: { d: Dilemma; cat: string }) {
  return (
    <header className="dhead">
      <span className="dcat">{cat}</span>
      <h3 className="dtitle">{d.title}</h3>
      <p className="dprompt">{d.prompt}</p>
    </header>
  );
}

function consensusRank(options: string[], verdicts: ModelVerdict[]): string[] {
  const sum: Record<string, number> = {};
  const cnt: Record<string, number> = {};
  for (const opt of options) {
    sum[opt] = 0;
    cnt[opt] = 0;
  }
  for (const v of verdicts) {
    (v.ranking ?? []).forEach((opt, i) => {
      if (opt in sum) {
        sum[opt] += i;
        cnt[opt] += 1;
      }
    });
  }
  return [...options].sort(
    (a, b) => (cnt[a] ? sum[a] / cnt[a] : 99) - (cnt[b] ? sum[b] / cnt[b] : 99),
  );
}
