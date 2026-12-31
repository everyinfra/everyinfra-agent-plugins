# everyinfra — Official TypeScript / JavaScript SDK

[![n8n Official Verified Node Partner](https://img.shields.io/badge/n8n-Verified%20Node%20Partner-EA4B71?style=flat-square&logo=n8n&logoColor=white)](https://badges.n8n.io/954ad268-fdc3-4491-8810-1a9c19dab55f) [![npm version](https://img.shields.io/npm/v/everyinfra?style=flat-square&color=0A7F73)](https://www.npmjs.com/package/everyinfra)

> **v0.4.2** on npm (`everyinfra`) — one API key, one USD balance, **zero runtime dependencies** across **184 platforms (1,913 structured Data & SEO/GEO APIs)**, **platform-native video transcripts across 9 video platforms**, **17 live web search & SERP tools**, and OpenAI-compatible AI cleanup for topped-up accounts. Built for Node 18+, TypeScript pipelines, Edge runtimes, MCP servers, and AI agents.

- **Zero dependencies**: uses native Node 18+ `fetch` (no bloated dependency trees)
- **TypeScript ergonomics + live discovery**: autocomplete for `Platform`, `DataCapability`, and `SearchTool`, plus unauthenticated `ei.dataCatalog()` discovery across all **184 platforms / 1,913 APIs**
- **Production reliability built in**: automatic `Idempotency-Key` deduplication on `data()`, `Retry-After`-aware exponential backoff on transient `429 / 5xx`, and async job polling (`job()` / `waitJob()`)
- **Transparent USD pricing**: from **$0.56 / 1K calls** (`$2.50 / 1K min` long-video ASR); **Failed synchronous calls are not charged**; prepaid balance never expires

**Get an API Key:** [everyinfra.com/app](https://everyinfra.com/app?utm_source=npm&utm_medium=sdk&utm_campaign=d1-sdk-npm&arm=b1) · **Docs:** [everyinfra.com/en/docs](https://everyinfra.com/en/docs?utm_source=npm&utm_medium=sdk&utm_campaign=d1-sdk-npm&arm=b1) · **Pricing:** [everyinfra.com/en/pricing](https://everyinfra.com/en/pricing?utm_source=npm&utm_medium=sdk&utm_campaign=d1-sdk-npm&arm=b1) · **Remote MCP:** [everyinfra.com/en/mcp-server](https://everyinfra.com/en/mcp-server?utm_source=npm&utm_medium=sdk&utm_campaign=d1-sdk-npm&arm=b1)

---

## Install

```bash
npm install everyinfra
```

---

## Quick Start

```ts
import { EveryInfra } from "everyinfra";

const ei = new EveryInfra(process.env.EVERYINFRA_API_KEY);

// 1. Structured Public Data (184 platforms / 1,913 APIs)
const notes = await ei.data("xiaohongshu", "search", { keyword: "camping gear" });
const ttShop = await ei.data("tiktok", "shop_search", { keyword: "wireless earbuds", country: "US" });

// 2. Platform-Native Video Transcripts (9 platforms)
// $0.56/1K native captions; $2.50/1K min long-video ASR
const ytTranscript = await ei.data("youtube", "transcript", {
  url: "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
});

// 3. Live Web Search & Page Retrieval (17 tools)
const hits = await ei.search("web", { q: "best web scraping API", num: 10 });
const page = await ei.search("read", { url: "https://everyinfra.com/en/docs" });

// 4. Async Jobs (AI Search / deep collection)
const queued = await ei.data("chatgpt", "answer", { prompts: ["best scraping API"], country: "us" }, { mode: "async" });
const job = await ei.waitJob(queued.job_id);

// 5. OpenAI-Compatible AI API (free for topped-up accounts)
const summary = await ei.chat([
  { role: "user", content: "Summarize these product reviews as JSON." },
]);
```

---

## Why Structured Data Matters for Long-Context Agents (Claude Opus 5.6 · 1M Context)

Even with 1M-token windows like **Claude Opus 5.6**, dumping raw scraped HTML or bloated headless-browser DOMs wastes context tokens and degrades retrieval accuracy. `everyinfra` returns compact, schema-normalized JSON directly from **184 platforms (1,913 APIs)** so your TypeScript agent keeps its context budget for reasoning instead of HTML boilerplate.

---

## Platform-Native Video Transcripts (9 Video Platforms)

EveryInfra exposes dedicated per-platform transcript and subtitle capabilities — **$0.56 / 1K** for native captions and **$2.50 / 1K min** for long-video ASR:

| Platform | Capability (`platform`, `action`) |
|---|---|
| YouTube | `ei.data("youtube", "transcript", { url })` |
| TikTok | `ei.data("tiktok", "transcript", { url })` |
| Douyin | `ei.data("douyin", "transcript", { url })` |
| Bilibili | `ei.data("bilibili", "subtitles", { url })` |
| X (Twitter) | `ei.data("twitter", "video_transcript", { url })` |
| Reddit | `ei.data("reddit", "post_transcript", { url })` |
| Facebook | `ei.data("facebook", "post_transcript", { url })` |
| LinkedIn | `ei.data("linkedin", "transcript", { url })` |
| Youku | `ei.data("youku", "transcript", { url })` |

---

## Live Catalog Discovery & Type Safety

Fetch live parameters, availability, and USD per-call pricing anytime without authentication:

```ts
const catalog = await ei.dataCatalog();      // 184 platforms / 1,913 APIs
const tools = await ei.searchTools();        // 17 live search tools
```

## Reliability & Streaming Notes

- **Idempotency & Retries**: Every `ei.data()` call attaches a unique `Idempotency-Key` header reused across automatic retries so transient `429 / 502 / 503 / 504` retries never double-charge.
- **Timeouts**: Synchronous data requests return within 85s (`Failed synchronous calls are not charged`); for long-running AI search or deep collection, pass `{ mode: "async" }` and poll `ei.waitJob(jobId)`.
- **OpenAI Streaming**: For streaming (`stream: true`), point the official OpenAI SDK to `baseURL: "https://api.everyinfra.com/api/v1"` using your EveryInfra API key.

---

## Official Ecosystem & Verified Trust

- **Verified Remote MCP**: Glama **TDQS A (4.4 / 5.0)** · SealKeeper **Silver Active** · [everyinfra.com/en/mcp-server](https://everyinfra.com/en/mcp-server?utm_source=npm&utm_medium=sdk&utm_campaign=d1-sdk-npm&arm=b1)
- **Official Python SDK**: [`everyinfra` on PyPI](https://pypi.org/project/everyinfra/) (`v0.4.2`)
- **Official Go SDK**: [`github.com/everyinfra/everyinfra-agent-plugins/sdks/go`](https://pkg.go.dev/github.com/everyinfra/everyinfra-agent-plugins/sdks/go@v0.1.0)
- **Workflow Plugins**: Official n8n node [`n8n-nodes-everyinfra`](https://www.npmjs.com/package/n8n-nodes-everyinfra) · Official Dify Marketplace plugin (`everyinfra/everyinfra`)
- **Agent Toolkits & Multi-Language SDKs (Rust / Go / C# / Java / PHP / Ruby / TS / Python)**: [`everyinfra/everyinfra-agent-plugins`](https://github.com/everyinfra/everyinfra-agent-plugins)
- **Documentation & Pricing**: [everyinfra.com/en/docs](https://everyinfra.com/en/docs?utm_source=npm&utm_medium=sdk&utm_campaign=d1-sdk-npm&arm=b1) · [everyinfra.com/en/pricing](https://everyinfra.com/en/pricing?utm_source=npm&utm_medium=sdk&utm_campaign=d1-sdk-npm&arm=b1)
