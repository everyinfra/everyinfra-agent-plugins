# EveryInfra + Claude Agent SDK (Python & TypeScript)

Connect Anthropic's **Claude Agent SDK** (`claude-agent-sdk` for Python and `@anthropic-ai/claude-agent-sdk` for TypeScript) directly to **EveryInfra's hosted Remote MCP Server** (`https://api.everyinfra.com/mcp`) for deterministic structured JSON across **171 platforms (1,753 APIs)** and **17 web search / read / map / crawl tools** — with zero local Chrome, zero personal cookies, and transparent pay-as-you-go USD pricing.

> **Why EveryInfra with Claude Agent SDK?**
> - **10 unified MCP tools (`~3.5K` est. tokens)** instead of bloating context with 1,753 tool schemas.
> - **Drop-in Firecrawl v1 HTTP 410 alternative** (`read`, `map`, `crawl`, `web` from `$0.69/1K` USD) plus **171 live social, e-commerce, maps, and 9-platform video transcript APIs** from `$0.56/1K` USD.
> - **Instant no-signup Bearer API key (from `$10 USD`)**: [everyinfra.com/en/prepaid](https://everyinfra.com/en/prepaid?ref=d1-claude-sdk-b1) · Autonomous agent key flow (`POST /api/v1/prepaid-keys`): [everyinfra.com/auth.md](https://everyinfra.com/auth.md) · Free compact catalog: [api.everyinfra.com/api/v1/social/catalog?compact=1](https://api.everyinfra.com/api/v1/social/catalog?compact=1).

---

## Quick Start — Python (`claude-agent-sdk`)

```bash
pip install claude-agent-sdk
export ANTHROPIC_API_KEY="sk-ant-..."
export EVERYINFRA_API_KEY="ei_..."
python3 python/everyinfra_claude_agent.py "Compare top Amazon, TikTok Shop, and Reddit reviews for portable espresso makers"
```

Core configuration (`python/everyinfra_claude_agent.py`):

```python
from claude_agent_sdk import ClaudeAgentOptions, query
from everyinfra_claude_agent import build_everyinfra_mcp_server

options = ClaudeAgentOptions(
    mcp_servers={"everyinfra": build_everyinfra_mcp_server()},
    allowed_tools=["mcp__everyinfra__*"],
    max_turns=8,
)
```

---

## Quick Start — TypeScript (`@anthropic-ai/claude-agent-sdk`)

```bash
cd typescript
npm install
export ANTHROPIC_API_KEY="sk-ant-..."
export EVERYINFRA_API_KEY="ei_..."
node claude-agent-everyinfra.mjs "Read https://everyinfra.com/en/docs and summarize pricing and MCP auth"
```

Core configuration (`typescript/claude-agent-everyinfra.mjs`):

```js
import { query } from "@anthropic-ai/claude-agent-sdk";
import { createEveryInfraMcpServerConfig } from "./claude-agent-everyinfra.mjs";

for await (const msg of query({
  prompt: "Extract YouTube transcript and top Reddit discussions for Claude Agent SDK",
  options: {
    mcpServers: { everyinfra: createEveryInfraMcpServerConfig() },
    allowedTools: ["mcp__everyinfra__*"],
    maxTurns: 8,
  },
})) {
  if ("result" in msg) console.log(msg.result);
}
```

---

## Offline Unit Tests (Zero Network Calls)

```bash
python3 -m unittest discover -s python -p "test_*.py" -v
node --test typescript/test/claude-agent-sdk.test.mjs
```

## Endpoints & Auth Reference

| Mode | Live Endpoint | Auth |
|---|---|---|
| **Streamable HTTP (API Key)** | `https://api.everyinfra.com/mcp` | `Authorization: Bearer <EVERYINFRA_API_KEY>` |
| **Hosted OAuth 2.1 (CIMD)** | `https://api.everyinfra.com/mcp/all` | OAuth 2.1 (`auth.everyinfra.com`) or Bearer key |
| **Free Compact Catalog** | `https://api.everyinfra.com/api/v1/social/catalog?compact=1` | No key required (`171` platforms / `1,753` APIs) |

- **Console & API Keys**: [everyinfra.com/app](https://everyinfra.com/app?ref=d1-claude-sdk-b1)
- **Full Documentation**: [everyinfra.com/en/docs](https://everyinfra.com/en/docs?ref=d1-claude-sdk-b1)
- **Pricing (Pay-as-you-go USD)**: [everyinfra.com/en/pricing](https://everyinfra.com/en/pricing?ref=d1-claude-sdk-b1)
