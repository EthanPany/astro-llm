import type { AlmanacCard } from "../types";
import { ModelCard } from "./ModelCard";
import { Reveal } from "./Reveal";
import "./ModelGrid.css";

export function ModelGrid({ cards }: { cards: AlmanacCard[] }) {
  return (
    <section className="section">
      <div className="section-title">
        <h2 className="zh">今日模型运势榜</h2>
        <span className="en">Model Fortune Board</span>
      </div>
      <Reveal stagger className="model-grid">
        {cards.map((c, i) => (
          <ModelCard key={c.model_id} c={c} rank={i + 1} />
        ))}
      </Reveal>
    </section>
  );
}
