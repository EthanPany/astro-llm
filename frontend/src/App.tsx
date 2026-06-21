import { useCallback, useEffect, useState } from "react";
import { api } from "./api";
import type { DashboardPayload } from "./types";
import { useI18n } from "./i18n/I18nProvider";
import { useTheme } from "./theme/ThemeProvider";
import { getTheme } from "./theme/themes";
import { LAYOUTS } from "./layouts";
import { Background } from "./components/ui/Background";
import { BottomBar } from "./components/BottomBar";
import { MatchOverlay } from "./components/MatchOverlay";
import { McpModal } from "./components/McpModal";
import { DetailsModal } from "./components/DetailsModal";
import "./App.css";

const HOUR = 3600_000;

export default function App() {
  const { t } = useI18n();
  const { theme } = useTheme();
  const [dash, setDash] = useState<DashboardPayload | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [refreshing, setRefreshing] = useState(false);
  const [match, setMatch] = useState(false);
  const [mcp, setMcp] = useState(false);
  const [details, setDetails] = useState(false);

  const load = useCallback(async (live: boolean) => {
    try {
      const d = await api.dashboard(live);
      setDash(d);
      setError(null);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    }
  }, []);

  // initial load + hourly auto-update
  useEffect(() => {
    load(false);
    const id = setInterval(() => load(false), HOUR);
    return () => clearInterval(id);
  }, [load]);

  const refresh = async () => {
    setRefreshing(true);
    await load(true);
    setRefreshing(false);
  };

  if (error && !dash) {
    return (
      <>
        <Background />
        <div className="app-state">
          <h2>{t("common.error")}</h2>
          <p className="muted">{error}</p>
          <p className="muted"><code>make dev-backend</code> · <code>make seed</code></p>
        </div>
      </>
    );
  }
  if (!dash) {
    return (
      <>
        <Background />
        <div className="app-state">
          <div className="app-loader">✦</div>
          <p className="muted">{t("common.loading")}</p>
        </div>
      </>
    );
  }

  const Layout = LAYOUTS[getTheme(theme).layout] ?? LAYOUTS.aurora;
  return (
    <>
      <Background />
      <Layout dash={dash} onRefresh={refresh} refreshing={refreshing} onOpenMatch={() => setMatch(true)} />
      <BottomBar onMcp={() => setMcp(true)} onDetails={() => setDetails(true)} />
      <MatchOverlay open={match} onClose={() => setMatch(false)} dilemmas={dash.dilemmas} verdicts={dash.verdicts} cards={dash.cards} />
      <McpModal open={mcp} onClose={() => setMcp(false)} />
      <DetailsModal open={details} onClose={() => setDetails(false)} cards={dash.cards} />
    </>
  );
}
