# `@everyinfra/cloudflare-worker` — Official Cloudflare Workers & Edge Starter

Zero-dependency Web Standard **Cloudflare Workers** starter exposing clean edge endpoints backed by **EveryInfra** (**156 platforms / 1,595 structured APIs**, **17 live search tools**, **Google Custom Search JSON API Jan 1, 2027 EOL adapter**, **TwitterAPI.io HTTP 410 drop-in**, **clean Markdown reader/crawler**, and **9-platform vertical video transcripts**).

- Pay-as-you-go USD from **$0.56 / 1K calls** (per-key USD spend caps & RPM limits).
- Automatic `Idempotency-Key`, 429/502/503/504 backoff, and async `job_id` polling.
- Official docs: [everyinfra.com/en/docs](https://everyinfra.com/en/docs?ref=d1-cf-worker-b1)
- Official MCP Server: [everyinfra.com/en/mcp-server](https://everyinfra.com/en/mcp-server?ref=d1-cf-worker-b1)
- Get API Key: [everyinfra.com/app](https://everyinfra.com/app?ref=d1-cf-worker-b1)

## Edge Routes

| Route | Purpose |
|---|---|
| `GET /health` | Unauthenticated liveness probe |
| `GET /search?q=...&format=cse` | Live web search (`$0.69/1K`); optional `format=cse` returns legacy Google CSE `{kind, items}` shape |
| `GET /x?keyword=...` or `?username=...` | TwitterAPI.io HTTP 410 drop-in (`$0.79/1K` search / `$0.56/1K` timeline) |
| `POST /read` (`{"url","mode":"read\|map\|crawl"}`) | LLM-ready Markdown reader, sitemap mapper, and multi-page crawler |
| `GET /transcript?platform=youtube&url=...` | Platform-native captions (`$0.56/1K`) & long-video ASR (`$2.50/1K min`) across 9 video platforms |
| `POST /social/:platform/:action` | Any of EveryInfra's 156 platforms / 1,595 structured endpoints |

## Deploy & Local Verification

```bash
npx wrangler secret put EVERYINFRA_API_KEY
npx wrangler deploy

# Local unit tests (Node 22+)
node --test test/worker.test.ts
```
