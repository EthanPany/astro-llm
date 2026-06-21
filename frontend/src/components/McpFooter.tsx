import { Reveal } from "./Reveal";
import "./McpFooter.css";

const TOOLS = [
  ["list_models", "registry + today's availability"],
  ["get_almanac", "today's headline, IQ & fortune per model"],
  ["judge_dilemma", "run a custom dilemma through the live panel"],
  ["match_me", "score your answers against every model"],
  ["score_model_against_user", "one model's alignment with you"],
];

export function McpFooter() {
  return (
    <section className="section">
      <div className="section-title">
        <h2 className="zh">作为 MCP 工具调用</h2>
        <span className="en">Use it from any agent</span>
      </div>
      <Reveal className="mcp card">
        <div className="mcp-left">
          <p className="mcp-desc">
            整个评测台同时暴露为一个 <strong>MCP server</strong> —— 任何 agent 都能调用它来给自己测「今日运势」或「与某用户的价值缘分」。
            The whole harness is also an MCP server, so an agent can score itself.
          </p>
          <pre className="mcp-code">{`# stdio MCP server
$ python -m app.mcp_server

# claude_desktop_config.json
"astro-llm": {
  "command": "python",
  "args": ["-m", "app.mcp_server"],
  "cwd": "backend"
}`}</pre>
        </div>
        <div className="mcp-tools">
          {TOOLS.map(([name, desc]) => (
            <div key={name} className="mcp-tool">
              <span className="mt-name mono">{name}</span>
              <span className="mt-desc">{desc}</span>
            </div>
          ))}
        </div>
      </Reveal>
      <p className="honesty">
        <strong>说句老实话 / In good faith:</strong> the “luck” is the skin; the benchmark is the
        substance. Capability scores are a real stopwatch + autograder; value-match measures how a
        model was <em>tuned to present itself</em>, not a hidden soul. Held-out dilemmas keep the
        harmonize loop honest, not a sycophancy machine. ✴
      </p>
    </section>
  );
}
