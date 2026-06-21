import { Terminal } from "lucide-react";
import { useI18n } from "../i18n/I18nProvider";
import { Modal } from "./ui/Modal";
import "./McpModal.css";

const TOOLS = [
  ["list_models", "registry + today's availability"],
  ["get_almanac", "today's headline, IQ & fortune per model"],
  ["judge_dilemma", "run a custom dilemma through the live panel"],
  ["match_me", "score your answers against every model"],
  ["score_model_against_user", "one model's alignment with you"],
];

export function McpModal({ open, onClose }: { open: boolean; onClose: () => void }) {
  const { t } = useI18n();
  return (
    <Modal open={open} onClose={onClose} size="lg" title={<span><Terminal size={18} /> {t("mcp.title")}</span>}>
      <p className="muted" style={{ fontSize: 13.5, marginTop: 0 }}>{t("mcp.desc")}</p>
      <pre className="mcp-code">{`# stdio MCP server
$ python -m app.mcp_server

# claude_desktop_config.json
"astro-llm": {
  "command": "python",
  "args": ["-m", "app.mcp_server"],
  "cwd": "backend"
}`}</pre>
      <div className="mcp-tools-lab mono">{t("mcp.tools")}</div>
      <div className="mcp-tools">
        {TOOLS.map(([n, d]) => (
          <div key={n} className="mcp-tool">
            <span className="mono mt-n">{n}</span>
            <span className="mt-d">{d}</span>
          </div>
        ))}
      </div>
      <p className="mcp-honesty">{t("honesty.body")}</p>
    </Modal>
  );
}
