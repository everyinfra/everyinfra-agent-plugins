# `@everyinfra/langgraph-tools` — Official LangChain.js & LangGraph.js Toolkit

Zero-dependency TypeScript / Node.js toolkit connecting **LangGraph.js (`StateGraph` / `ToolNode`)** and **LangChain.js** agents to **EveryInfra** — **156 platforms / 1,595 structured APIs**, **17 live search tools**, **TwitterAPI.io HTTP 410 drop-in X endpoints**, **clean web Markdown reader/crawler**, and **9-platform vertical video transcripts**.

- Pay-as-you-go USD from **$0.56 / 1K calls** (per-key USD spend caps & RPM limits).
- Automatic `Idempotency-Key`, 429/502/503/504 exponential backoff, and async `job_id` polling.
- Official docs: [everyinfra.com/en/docs](https://everyinfra.com/en/docs?ref=d1-lgjs-b1)
- Official MCP Server: [everyinfra.com/en/mcp-server](https://everyinfra.com/en/mcp-server?ref=d1-lgjs-b1)
- Get API Key: [everyinfra.com/app](https://everyinfra.com/app?ref=d1-lgjs-b1)

## Quick Start (`StateGraph` Tool Node)

```ts
import {
  createEveryInfraLangGraphTools,
  createEveryInfraToolNode,
} from "./src/index.ts";

const tools = createEveryInfraLangGraphTools(); // reads EVERYINFRA_API_KEY
const toolNode = createEveryInfraToolNode();

// Bind `tools` to your chat model and add `toolNode` to your LangGraph StateGraph:
// graph.addNode("tools", toolNode);
```

## Included Tools (5)

| Tool | Endpoint | Pricing Anchor |
|---|---|---|
| `everyinfra_web_search` | `POST /api/v1/search` (17 tools; Google CSE Jan 1, 2027 EOL replacement) | From `$0.69/1K` |
| `everyinfra_web_reader` | `POST /api/v1/search` (`read` / `map` / `crawl`) | Pay-as-you-go USD |
| `everyinfra_x_search` | `POST /api/v1/social` (`twitter.search` / `twitter.user_posts`) | `$0.79/1K` search / `$0.56/1K` timeline |
| `everyinfra_social_data` | `POST /api/v1/social` (156 platforms / 1,595 structured endpoints) | From `$0.56/1K` |
| `everyinfra_video_transcript` | Platform-native captions (`youtube`, `tiktok`, `douyin`, `bilibili`, `twitter`, `reddit`, `facebook`, `linkedin`, `youku`) | `$0.56/1K` native captions / `$2.50/1K min` long-video ASR |

## Local Verification

```bash
node --test test/index.test.ts
```
