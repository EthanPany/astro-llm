import type { DashboardPayload } from "../types";
import { useI18n } from "../i18n/I18nProvider";
import { HeroPanel } from "./HeroPanel";
import { ModelCard } from "./ModelCard";
import { TopBar } from "./TopBar";
import { TrendPanel } from "./TrendPanel";
import "./Dashboard.css";

export function Dashboard({
  dash,
  onRefresh,
  refreshing,
  onOpenMatch,
}: {
  dash: DashboardPayload;
  onRefresh: () => void;
  refreshing: boolean;
  onOpenMatch: () => void;
}) {
  const { t } = useI18n();
  return (
    <div className="dash">
      <TopBar dash={dash} onRefresh={onRefresh} refreshing={refreshing} />

      <div className="dash-grid">
        <div className="dash-hero">
          <HeroPanel dash={dash} onOpenMatch={onOpenMatch} />
        </div>
        <div className="dash-trend">
          <TrendPanel trend={dash.trend} cards={dash.cards} />
        </div>
      </div>

      <section className="board">
        <div className="panel-head board-head">
          <span className="ttl">{t("grid.title")}</span>
          <span className="sub">{t("grid.sub")}</span>
        </div>
        <div className="board-grid">
          {dash.cards.map((c, i) => (
            <ModelCard key={c.model_id} c={c} rank={i + 1} />
          ))}
        </div>
      </section>
    </div>
  );
}
