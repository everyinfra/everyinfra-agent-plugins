# langchain-everyinfra

[![n8n Verified Node Partner](https://img.shields.io/badge/n8n-Verified%20Node%20Partner-FF6D5A?logo=n8n&logoColor=white)](https://badges.n8n.io/954ad268-fdc3-4491-8810-1a9c19dab55f) [![EveryInfra MCP Server](https://glama.ai/mcp/servers/everyinfra/everyinfra-agent-plugins/badges/score.svg)](https://glama.ai/mcp/servers/everyinfra/everyinfra-agent-plugins)

> **Stateless Read-Only Remote MCP**: `https://api.everyinfra.com/mcp` (`10` meta-tools, `9/10 readOnlyHint: true`, `10/10 destructiveHint: false`) · **Docs**: [everyinfra.com/en/mcp-server](https://everyinfra.com/en/mcp-server?ref=d1-pypi-0102) · **Billing**: Pure USD from `$0.56/1K` — **Failed synchronous calls are not charged.**

Official [LangChain](https://python.langchain.com) & [LangGraph](https://langchain-ai.github.io/langgraph/) integration for [EveryInfra](https://everyinfra.com/en/docs?ref=d1-lc-readme-b1).

Give your AI agents access to **1,914 structured data APIs across 184 platforms**, **clean web Markdown/crawl document loading (`EveryInfraWebLoader`, drop-in replacement for Firecrawl v1 HTTP 410 at `$0.69/1K`)**, **platform-native video transcripts across 9 video platforms**, and **17 live web search tools** behind one API key — pay-as-you-go USD starting at **$0.56 per 1,000 calls** with per-key USD spend caps and RPM limits.

## Installation

```bash
pip install langchain-everyinfra
export EVERYINFRA_API_KEY="ei_..."
```

Get your API key in the [EveryInfra Console](https://everyinfra.com/app?ref=d1-lc-install-b1).

## Quick Start

### 0. Migrating from `FireCrawlLoader` (Firecrawl v1 HTTP 410)? Drop-In `EveryInfraWebLoader` (`$0.69 / 1K`)

```python
from langchain_everyinfra import EveryInfraWebLoader

# Single page Markdown/text (replaces Firecrawl /v1/scrape)
docs = EveryInfraWebLoader(url="https://everyinfra.com/en/docs", mode="read").load()

# Multi-page crawl with natural-language instructions (replaces Firecrawl /v1/crawl)
crawled = EveryInfraWebLoader(
    url="https://everyinfra.com/en/docs",
    mode="crawl",
    num=5,
    instructions="authentication and pricing guides",
).load()

# Fast site URL map (replaces Firecrawl /v1/map)
site_map = EveryInfraWebLoader(url="https://everyinfra.com", mode="map", num=20).load()
```

### 1. Xiaohongshu (RedNote) 6 High-Demand Workflows (21 Sync APIs)

20 sync endpoints at **$5.56 / 1K** + Pugongying creator square (`pgy_content_square`) at **$16.00 / 1K** — no cookies or browser required ([Xiaohongshu API Docs](https://everyinfra.com/en/xiaohongshu-api?ref=d1-xhs-wf-b1)):

```python
from langchain_everyinfra import EveryInfraXiaohongshuTool

xhs = EveryInfraXiaohongshuTool()
notes = xhs.invoke({"scenario": "search", "keyword": "露营装备"})
comments = xhs.invoke({"scenario": "comments_batch", "urls": ["https://www.xiaohongshu.com/explore/..."]})
creators = xhs.invoke({"scenario": "pgy_content_square", "keyword": "美妆测评"})
products = xhs.invoke({"scenario": "product_search", "keyword": "防晒霜"})
```

### 2. Structured Data Tool (All 127 Platforms / 1,914 APIs)

```python
from langchain_everyinfra import EveryInfraDataTool

tool = EveryInfraDataTool()

# Search Xiaohongshu, Douyin, TikTok Shop, Amazon, Google Maps, LinkedIn, etc.
result = tool.invoke({
    "platform": "tiktok",
    "action": "shop_search",
    "params": {"keyword": "wireless earbuds", "country": "US"},
})
```

### 2. Platform-Native Video Transcript Document Loader (9 Platforms)

Strictly per-platform vertical endpoints (`youtube/transcript`, `tiktok/transcript`, `douyin/transcript`, `bilibili/subtitles`, `twitter/video_transcript`, `reddit/post_transcript`, `facebook/post_transcript`, `linkedin/transcript`, `youku/transcript`) — **$0.56/1K** native captions, **$2.50/1K min** long-video ASR:

```python
from langchain_everyinfra import EveryInfraTranscriptLoader

loader = EveryInfraTranscriptLoader(
    platform="youtube",
    urls=["https://www.youtube.com/watch?v=dQw4w9WgXcQ"],
)
docs = loader.load()
print(docs[0].page_content[:300])
```

### 3. Web Search Tool (17 Tools) & Toolkit for LangGraph Agents

```python
from langchain_everyinfra import EveryInfraToolkit

tools = EveryInfraToolkit().get_tools()  # [EveryInfraDataTool, EveryInfraXiaohongshuTool, EveryInfraPinduoduoTool, EveryInfraSearchTool]
```

## Built-In Reliability for Production Agents

- **Automatic Async Job Polling**: Long-running AI search (`chatgpt/answer`, `perplexity/answer`, `ai_answers/answer`) and deep scraping jobs automatically poll `GET /api/v1/jobs/{job_id}` until completion.
- **Overnight Exponential Backoff**: Automatically retries transient `429 / 502 / 503 / 504` responses (`2s -> 5s -> 12s`).
- **Automatic `Idempotency-Key`**: Prevents duplicate billing across retry windows.

## Links

- Documentation: [everyinfra.com/en/docs](https://everyinfra.com/en/docs?ref=d1-lc-docs-b1)
- Pricing (USD): [everyinfra.com/en/pricing](https://everyinfra.com/en/pricing?ref=d1-lc-price-b1)
- Remote MCP Server: [everyinfra.com/en/mcp-server](https://everyinfra.com/en/mcp-server?ref=d1-lc-mcp-b1)
- Console & API Keys: [everyinfra.com/app](https://everyinfra.com/app?ref=d1-lc-app-b1)


## Machine-Readable Docs & New Endpoints
- MCP Server Spec (Markdown): https://everyinfra.com/en/mcp-server.md (Remote MCP: `https://api.everyinfra.com/mcp`)
- Google Jobs API: https://everyinfra.com/en/google-jobs-api | Instagram Transcript: https://everyinfra.com/en/instagram-api/post_transcript | Google Maps Reviews: https://everyinfra.com/en/google-maps-reviews-api
- Billing: Pure pay-as-you-go USD from $0.56/1K. Failed synchronous calls are not charged.
