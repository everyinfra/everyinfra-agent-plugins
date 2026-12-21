---
name: firecrawl-v1-migration
description: Migrate Firecrawl v1 HTTP 410 workflows (/v1/scrape, /v1/map, /v1/crawl, /v1/search) to EveryInfra's unified search and extraction endpoints (read, map, crawl, web) via Remote MCP, REST API, CLI, LangChain, or n8n. Use whenever a codebase or agent hits Firecrawl v1 410 errors or needs clean Markdown extraction and site crawling.
---

# Firecrawl v1 HTTP 410 migration to EveryInfra

Use EveryInfra's unified `POST https://api.everyinfra.com/api/v1/search` endpoint (or `everyinfra_search` via Remote MCP) as a drop-in replacement for retired Firecrawl v1 endpoints returning HTTP 410.

## Endpoint mapping

| Legacy Firecrawl v1 endpoint | EveryInfra `everyinfra_search` tool | Exact request parameters |
|---|---|---|
| `POST /v1/scrape` | `read` | `{"tool": "read", "url": "https://example.com/docs"}` |
| `POST /v1/map` | `map` | `{"tool": "map", "url": "https://example.com", "num": 20}` |
| `POST /v1/crawl` | `crawl` | `{"tool": "crawl", "url": "https://example.com/docs", "num": 5, "instructions": "authentication and reference guides"}` |
| `POST /v1/search` | `web` | `{"tool": "web", "q": "agentic web retrieval", "num": 10}` |

## Strict parameter rules

- Always pass `url` for `read`, `map`, and `crawl` (plus optional `num`, and `instructions` for `crawl`).
- Always pass `q` (never `query`) for `web`, `deep`, `news`, `forum`, `scholar`, `semantic`, `shopping`, `places`, and `crosscheck`.
- Unknown parameters return HTTP 422 with the accepted parameter list, so verify parameters before batch runs.

## Migration steps by stack

1. **CLI (`@everyinfra/cli` or `everyinfra-cli`)**:
   - Single page Markdown: `everyinfra read "https://example.com/docs"` (alias: `everyinfra scrape "https://example.com/docs"`)
   - Site URL tree: `everyinfra map "https://example.com" --num 20 --jsonl`
   - Multi-page crawl: `everyinfra crawl "https://example.com/docs" "authentication and reference" --num 5`
   - Web search: `everyinfra search "agentic RAG" --tool web --num 5 --jsonl`
2. **LangChain (`langchain-everyinfra`)**:
   - Replace `FireCrawlLoader` with `EveryInfraWebLoader(url="https://example.com/docs", mode="read" | "map" | "crawl")`.
3. **n8n Cloud & self-hosted**:
   - Replace broken Firecrawl HTTP nodes with native HTTP Request nodes calling `POST https://api.everyinfra.com/api/v1/search` with Bearer authentication and an `Idempotency-Key` header, or import template `16-firecrawl-410-migration-rag-crawler-ai-agent.json` from `everyinfra/n8n-nodes-everyinfra`.
4. **Remote MCP**:
   - Connect `https://api.everyinfra.com/mcp/all` and invoke `everyinfra_search` directly without running a local headless browser.

## Verification checklist

- Confirm your EveryInfra API key is stored in a secret manager or host credential store (never hardcoded in source files).
- Add an `Idempotency-Key` header on automated crawl retries to avoid duplicate requests across retries.
- Configure per-key request quotas and RPM limits in the EveryInfra console before launching scheduled crawls.
