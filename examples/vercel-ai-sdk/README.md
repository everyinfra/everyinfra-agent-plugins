# Vercel AI SDK + EveryInfra Hosted Remote MCP Example

Connect **Vercel AI SDK** (`generateText` / `streamText` + `experimental_createMCPClient`) directly to **EveryInfra Hosted Remote MCP** (`https://api.everyinfra.com/mcp`) for structured public web data across **171 platforms (1,753 APIs, 11 categories)** and **17 standalone web search / read / map / crawl tools** under one Bearer API key.

- **Remote MCP Endpoint (Streamable HTTP)**: `https://api.everyinfra.com/mcp` (`10` unified tools, `~3.5K` est. tokens; Official MCP Registry `com.everyinfra/everyinfra@1.2.8`)
- **Free Live Compact Catalog (No Key)**: `GET https://api.everyinfra.com/api/v1/social/catalog?compact=1`
- **Agent Auth Guide**: [https://everyinfra.com/auth.md](https://everyinfra.com/auth.md)
- **Get API Key**: [Console](https://everyinfra.com/app?ref=d1-vercel-mcp-b1&ui_locales=en) · [Instant $10 Prepaid Key](https://everyinfra.com/en/prepaid?ref=d1-vercel-mcp-b1) · [Docs](https://everyinfra.com/en/docs?ref=d1-vercel-mcp-b1)

## 10-Line Zero-Boilerplate Quickstart (`generateText` + Remote MCP)

```js
import { experimental_createMCPClient as createMCPClient, generateText } from "ai";
import { openai } from "@ai-sdk/openai";

const mcp = await createMCPClient({
  transport: { type: "http", url: "https://api.everyinfra.com/mcp", headers: { Authorization: `Bearer ${process.env.EVERYINFRA_API_KEY}` } },
});
try {
  const { text } = await generateText({ model: openai("gpt-4o-mini"), tools: await mcp.tools(), maxSteps: 5, prompt: "Find top 5 Reddit posts in r/SaaS asking for scraping APIs and summarize their pain points." });
  console.log(text);
} finally { await mcp.close(); }
```

## Why EveryInfra Remote MCP for Vercel AI SDK vs Single-Ecosystem / Credit-Ladder Tools

| Dimension | EveryInfra Hosted Remote MCP | Narrow Single-Vertical / Credit-Ladder Tools |
|---|---|---|
| **Platform & API Coverage** | **171 platforms / 1,753 structured APIs** across 11 categories + **17 web search/read/map/crawl tools** | Typically `<100` platforms; misses cross-border marketplaces (`coupang`, `wildberries`, `taobao`, `xiaohongshu`, `keeta` HK+GCC) |
| **Pricing Model** | **Transparent pay-as-you-go USD from `$0.56/1K`** (zero monthly fees, per-key USD spend caps & RPM limits) | Opaque credit ladders (`1x–62x` variable credit multipliers) or fixed monthly subscriptions |
| **Context Footprint** | **`10` unified MCP tools (~`3.5K` est. tokens)** + free live schema discovery | Heavy per-endpoint tool schemas or stale bundled snapshots |
| **Video Transcripts** | **9 per-platform native caption endpoints (`$0.56/1K`)** + long-video ASR (`$2.50/1K min`) | Missing or requires separate transcription vendor |

## Scenario: Reddit 2027 API Migration with `streamText`

Teams migrating off restricted Reddit OAuth / commercial Data API quotas can switch to EveryInfra's **25 live Reddit endpoints** (from `$0.56/1K` USD: `search`, `subreddit_posts`, `post_detail`, `comments`, `user_posts`) directly inside Vercel AI SDK `streamText` without managing OAuth app reviews or residential proxies:

```bash
cp .env.example .env
# Set EVERYINFRA_API_KEY and OPENAI_API_KEY
npm install
npm run stream:reddit
```

## Run Offline Unit Tests (Zero Network Required)

```bash
npm test
```

All tests hard-block outbound `fetch` and verify Streamable HTTP config generation, `generateText` / `streamText` lifecycle cleanup, missing-key `auth.md` flywheel, and verified Reddit 2027 migration payloads offline.
