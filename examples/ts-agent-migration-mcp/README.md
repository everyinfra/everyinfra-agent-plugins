# TypeScript / Node.js AI Agent Migration & Remote MCP (10-Tool) Kit

> **One API key, one pay-as-you-go USD balance across 184 platforms (1,914 structured Data & SEO/GEO APIs: Data APIs 164/1,842 + SEO/GEO 20/72) + 17 live AI search tools.** Starting from `$0.56 / 1K` calls. **Failed synchronous calls are not charged.** Operated by **EveryInfra LLC**.

Zero-dependency TypeScript & Node.js (`>= 18`) starter kit built for teams migrating AI agents to EveryInfra via **Remote MCP (10 live tools)**, **Vercel AI SDK**, or **OpenAI Agents SDK**:

1. **Direct Remote MCP (10 Live Tools)** — connect straight to `https://api.everyinfra.com/mcp` (Global) or `https://api-cn.everyinfra.com/mcp` (China Mainland Direct) with zero SDK bloat.
2. **SerpApi -> EveryInfra Search & SERP** — drop-in query mapper to `POST /api/v1/search` (`$0.694/1K` standard / `$1.39/1K` deep) and `POST /api/v1/social` (`google_search`).
3. **TwitterAPI.io HTTP 410 Sunset -> EveryInfra X/Twitter Sync API** — 1-line route adapter for `advanced_search`, `user/info`, `user/last_tweets`, and `tweet/replies` from `$0.56/1K`.
4. **Xiaohongshu (RedNote) 23 Sync APIs** — structured note search, detail, `comments_batch`, and transcripts (`$5.56/1K` standard endpoints, zero cookies/browser).

Links: [Get API Key](https://everyinfra.com/app?ref=d1-ts-mig-0102) · [API Docs](https://everyinfra.com/en/docs?ref=d1-ts-mig-0102) · [Pricing (USD)](https://everyinfra.com/en/pricing?ref=d1-ts-mig-0102) · [Remote MCP Guide](https://everyinfra.com/en/mcp-server?ref=d1-ts-mig-0102) · [X/Twitter API](https://everyinfra.com/en/twitter-api?ref=d1-ts-mig-0102) · [Xiaohongshu API](https://everyinfra.com/en/xiaohongshu-api?ref=d1-ts-mig-0102)

---

## Live 10-Tool Remote MCP Roster (`POST https://api.everyinfra.com/mcp`)

Verified live against `POST https://api.everyinfra.com/mcp` (`9/10` `readOnlyHint: true`, `10/10` `destructiveHint: false`):

| # | Tool Name | Auth Required | Safety Annotations | Purpose |
| --- | --- | --- | --- | --- |
| 1 | `everyinfra_list_capabilities` | Free / Unauth | `readOnly=true`, `destructive=false` | Discover platforms & actions (`platform`, `query`) |
| 2 | `everyinfra_call_api` | Bearer Key | `readOnly=true`, `destructive=false` | Call any of 1,914 structured APIs (`max_cost_usd`, `preferLatencyUnderMs`, `requireFields`) |
| 3 | `everyinfra_get_job` | Bearer Key | `readOnly=true`, `destructive=false` | Poll async job results (free) |
| 4 | `everyinfra_chat` | Bearer Key | `readOnly=true`, `destructive=false` | OpenAI-compatible text model cleanup/extraction |
| 5 | `everyinfra_search` | Bearer Key | `readOnly=true`, `destructive=false` | Run any of 17 live AI search/read/crawl tools |
| 6 | `everyinfra_get_account` | Bearer Key | `readOnly=true`, `destructive=false` | Read account status & USD balance (free) |
| 7 | `everyinfra_list_requests` | Bearer Key | `readOnly=true`, `destructive=false` | Inspect recent call audit logs (free) |
| 8 | `everyinfra_get_topup_link` | Bearer Key | `readOnly=true`, `destructive=false` | Fetch console top-up link & balance (free) |
| 9 | `everyinfra_create_ticket` | Bearer Key | `readOnly=false`, `destructive=false` | Open a human support ticket |
| 10 | `everyinfra_get_ticket` | Bearer Key | `readOnly=true`, `destructive=false` | Read support ticket status & messages |

---

## Quickstart (Zero External Dependencies)

```bash
export EVERYINFRA_API_KEY="<your-everyinfra-api-key>"
# Optional: China Mainland Direct
# export EVERYINFRA_BASE_URL="https://api-cn.everyinfra.com"

# Run the offline unit test suite (8 tests, $0 spend)
cd examples/ts-agent-migration-mcp
npm test
```

### 1. Direct Remote MCP Discovery & Call

```ts
import { createEveryInfraMcpClient } from "./src/mcp-client.mjs";

const mcp = createEveryInfraMcpClient({
  apiKey: process.env.EVERYINFRA_API_KEY,
  // baseUrl: "https://api-cn.everyinfra.com", // optional China mainland direct
});

const tools = await mcp.listTools(); // returns all 10 live MCP tools
const result = await mcp.callTool("everyinfra_call_api", {
  platform: "twitter",
  action: "search",
  params: { query: "vercel ai sdk mcp", count: 10 },
  max_cost_usd: 0.05,
});
```

### 2. SerpApi, TwitterAPI.io HTTP 410 & Xiaohongshu Drop-In Adapters

```ts
import {
  migrateSerpApiQuery,
  migrateTwitterApi410,
  xiaohongshuAgentPipeline,
} from "./src/migrations.mjs";

// SerpApi -> EveryInfra live search ($0.694/1K standard)
const serp = await migrateSerpApiQuery({
  q: "structured web data api",
  engine: "google",
  gl: "us",
  hl: "en",
  num: 10,
});

// TwitterAPI.io HTTP 410 -> EveryInfra X/Twitter sync API
const tweets = await migrateTwitterApi410("/twitter/tweet/advanced_search", {
  query: "AI agent data api",
  limit: 20,
});

// Xiaohongshu (RedNote) structured search & batch comments
const notes = await xiaohongshuAgentPipeline("search", {
  keyword: "AI Agent 工作流",
  page: 1,
}, { maxCostUsd: 0.05 });
```

### 3. Wire into Vercel AI SDK or OpenAI Agents SDK

```ts
import { buildVercelAiTools, buildOpenAiAgentTools } from "./src/migrations.mjs";

// Vercel AI SDK: pass directly into generateText({ model, tools })
const vercelTools = buildVercelAiTools({ apiKey: process.env.EVERYINFRA_API_KEY });

// OpenAI Agents SDK / Responses API: function definitions + executor map
const openaiTools = buildOpenAiAgentTools({ apiKey: process.env.EVERYINFRA_API_KEY });
```

---

## Security & Supply-Chain Architecture (Zero-Install Remote HTTPS MCP)

To avoid local `stdio` package supply-chain exposure (`npx` / `uvx` binaries running with full host filesystem and `.env` access, as highlighted by StepSecurity's Dec 2026 disclosure of 23 look-alike PyPI/npm MCP packages), connect directly over HTTPS to `https://api.everyinfra.com/mcp` (`10` fixed meta-tools: **`9/10` `readOnlyHint: true`**, **`10/10` `destructiveHint: false`**) and isolate every agent or laptop behind a hard USD spend cap via `POST /api/v1/customer-keys`:

```bash
# 1. Zero-install live audit of all 10 MCP tool annotations (no package install, no API key)
curl -sS https://api.everyinfra.com/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}' \
| python3 -c 'import sys,json; ts=json.load(sys.stdin)["result"]["tools"]; ro=sum(t["annotations"]["readOnlyHint"] for t in ts); nd=sum(not t["annotations"]["destructiveHint"] for t in ts); print(f"tools={len(ts)} readOnly={ro}/{len(ts)} nonDestructive={nd}/{len(ts)}")'

# 2. Mint a $5.00 hard-capped USD key for one agent or laptop (idempotent on order_id)
curl -sS -X POST https://api.everyinfra.com/api/v1/customer-keys \
  -H "Authorization: Bearer $EVERYINFRA_MANAGEMENT_KEY" \
  -H "Content-Type: application/json" \
  -d '{"order_id":"create:ts-agent-01","customer_id":"ts-agent-01","spend_limit_usd":5}'

# 3. Instant kill-switch without affecting other keys
# curl -sS -X POST https://api.everyinfra.com/api/v1/customer-keys/<key_id>/disable \
#   -H "Authorization: Bearer $EVERYINFRA_MANAGEMENT_KEY"
```

See [Per-Key USD Spend Limits](https://everyinfra.com/en/customer-keys?ref=d1-mcp-sec-0102) · [Remote MCP Guide](https://everyinfra.com/en/mcp-server?ref=d1-mcp-sec-0102) · [Pricing (USD)](https://everyinfra.com/en/pricing?ref=d1-mcp-sec-0102).

