# `@everyinfra/nextjs-starter` — Official Next.js App Router & Vercel Edge Starter

Zero-dependency **Next.js App Router / Vercel Edge Route Handlers** starter powered by **EveryInfra** (**156 platforms / 1,595 structured APIs**, **17 live search tools**, **Google Custom Search JSON API Jan 1, 2027 EOL adapter**, **TwitterAPI.io HTTP 410 drop-in**, **clean Markdown reader/crawler**, and **9-platform vertical video transcripts**).

- Pay-as-you-go USD from **$0.56 / 1K calls** (per-key USD spend caps & RPM limits).
- Works on both **Node.js** and **Vercel Edge (`export const runtime = "edge"`)** with automatic `Idempotency-Key`, 429/502/503/504 backoff, and async `job_id` polling.
- Official docs: [everyinfra.com/en/docs](https://everyinfra.com/en/docs?ref=d1-next-edge-b1)
- Official MCP Server: [everyinfra.com/en/mcp-server](https://everyinfra.com/en/mcp-server?ref=d1-next-edge-b1)
- Get API Key: [everyinfra.com/app](https://everyinfra.com/app?ref=d1-next-edge-b1)

## Quick Start (`app/api/everyinfra/search/route.ts`)

```ts
import { createSearchRoute } from "./src/handlers.ts";

export const runtime = "edge";
export const GET = createSearchRoute(); // reads EVERYINFRA_API_KEY
```

Available route factories:
- `createSearchRoute()` — `GET /api/everyinfra/search?q=...&format=cse` (`$0.69/1K`; optional Google CSE `{kind, items}` adapter)
- `createXRoute()` — `GET /api/everyinfra/x?keyword=...` or `?username=...` (TwitterAPI.io 410 drop-in)
- `createWebReaderRoute()` — `POST /api/everyinfra/read` (`{"url","mode":"read|map|crawl"}`)
- `createTranscriptRoute()` — `GET /api/everyinfra/transcript?platform=youtube&url=...` (`$0.56/1K` native captions / `$2.50/1K min` long-video ASR)

## Local Verification

```bash
node --test test/handlers.test.ts
```
