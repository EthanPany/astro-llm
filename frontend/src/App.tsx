import { useEffect, useMemo, useState } from "react";
import { api } from "./api";
import type { DashboardPayload, HumanAnswer } from "./types";
import { Header } from "./components/Header";
import { HeroAlmanac } from "./components/HeroAlmanac";
import { ModelGrid } from "./components/ModelGrid";
import { TrendChart } from "./components/TrendChart";
import { CompareTable } from "./components/CompareTable";
import { JudgePanel } from "./components/JudgePanel";
import { MatchSection } from "./components/MatchSection";
import { McpFooter } from "./components/McpFooter";
import "./App.css";

export default function App() {
  const [dash, setDash] = useState<DashboardPayload | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [refreshing, setRefreshing] = useState(false);
  const [answers, setAnswers] = useState<Record<string, HumanAnswer>>({});

  useEffect(() => {
    api.dashboard().then(setDash).catch((e) => setError(String(e)));
  }, []);

  // seed ranking dilemmas with their default option order so the panel is "ready"
  useEffect(() => {
    if (!dash) return;
    setAnswers((prev) => {
      const next = { ...prev };
      for (const d of dash.dilemmas) {
        if (d.type === "ranking" && !next[d.id]) {
          next[d.id] = { dilemma_id: d.id, ranking: [...d.options] };
        }
      }
      return next;
    });
  }, [dash]);

  const onAnswer = (a: HumanAnswer) =>
    setAnswers((prev) => ({ ...prev, [a.dilemma_id]: a }));

  const refresh = async () => {
    setRefreshing(true);
    try {
      setDash(await api.dashboard(true));
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setRefreshing(false);
    }
  };

  const totalDilemmas = useMemo(() => dash?.dilemmas.length ?? 0, [dash]);

  if (error && !dash) {
    return (
      <div className="app loading">
        <h2>无法加载数据 / Could not load</h2>
        <p className="muted">{error}</p>
        <p className="muted">
          后端在运行吗？ <code>make dev-backend</code>，并确认已 <code>make seed</code>。
        </p>
      </div>
    );
  }

  if (!dash) {
    return (
      <div className="app loading">
        <div className="loader">✴</div>
        <p className="muted">观星中… consulting the stars…</p>
      </div>
    );
  }

  return (
    <div className="app">
      <Header dash={dash} onRefresh={refresh} refreshing={refreshing} />
      <HeroAlmanac dash={dash} />
      <ModelGrid cards={dash.cards} />
      <TrendChart trend={dash.trend} cards={dash.cards} />
      <CompareTable cards={dash.cards} />
      <JudgePanel
        dilemmas={dash.dilemmas}
        verdicts={dash.verdicts}
        cards={dash.cards}
        answers={answers}
        onAnswer={onAnswer}
      />
      <MatchSection answers={answers} totalDilemmas={totalDilemmas} cards={dash.cards} />
      <McpFooter />
      <footer className="app-footer muted">
        Astro-LLM · 大模型黄历 — a personal eval harness in almanac's clothing. {dash.cards.length} models ·{" "}
        source: {dash.source}.
      </footer>
    </div>
  );
}
