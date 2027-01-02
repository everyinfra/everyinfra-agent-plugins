# llama-index-tools-everyinfra

[![n8n Verified Node Partner](https://img.shields.io/badge/n8n-Verified%20Node%20Partner-FF6D5A?logo=n8n&logoColor=white)](https://badges.n8n.io/954ad268-fdc3-4491-8810-1a9c19dab55f) [![EveryInfra MCP Server](https://glama.ai/mcp/servers/everyinfra/everyinfra-agent-plugins/badges/score.svg)](https://glama.ai/mcp/servers/everyinfra/everyinfra-agent-plugins)

> **Stateless Read-Only Remote MCP**: `https://api.everyinfra.com/mcp` (`10` meta-tools, `9/10 readOnlyHint: true`, `10/10 destructiveHint: false`) · **Docs**: [everyinfra.com/en/mcp-server](https://everyinfra.com/en/mcp-server?ref=d1-llama-0102) · **Billing**: Pure USD from `$0.56/1K` — **Failed synchronous calls are not charged.**

Official [LlamaIndex](https://www.llamaindex.ai/) ToolSpec for [EveryInfra](https://everyinfra.com/en/docs?ref=d1-li-readme-b1).

Give your LlamaIndex agents and RAG pipelines direct access to **1,914 structured data APIs across 184 platforms**, **`web_crawl`** (drop-in `$0.69/1K` replacement for Firecrawl v1 HTTP 410 `read`/`map`/`crawl`), **21 sync Xiaohongshu (RedNote) endpoints**, **platform-native video transcripts across 9 video platforms**, and **17 live web search tools** behind one API key — pay-as-you-go USD from **$0.56 per 1,000 calls** with per-key USD spend caps and RPM limits.

## Install

```bash
pip install llama-index-tools-everyinfra
export EVERYINFRA_API_KEY="ei_..."
```

Get your API key at [everyinfra.com/app](https://everyinfra.com/app?ref=d1-li-install-b1).

## Quick Start

```python
from llama_index.tools.everyinfra import EveryInfraToolSpec

tool_spec = EveryInfraToolSpec()
tools = tool_spec.to_tool_list()

# Drop-in replacement for Firecrawl v1 HTTP 410 (/v1/scrape -> read, /v1/map -> map, /v1/crawl -> crawl — $0.69/1K)
markdown = tool_spec.web_crawl("https://everyinfra.com/en/docs", mode="read")
site_map = tool_spec.web_crawl("https://everyinfra.com", mode="map", num=20)

# Featured: Xiaohongshu (RedNote) 23 sync APIs ($5.56/1K; Pugongying $16.00/1K)
notes = tool_spec.xiaohongshu_workflow("search", keyword="露营装备")
comments = tool_spec.xiaohongshu_workflow("comments_batch", urls=["https://www.xiaohongshu.com/explore/..."])
creators = tool_spec.xiaohongshu_workflow("pgy_content_square", keyword="美妆测评")

# Platform-native video transcripts ($0.56/1K native captions; $2.50/1K min ASR)
transcript = tool_spec.extract_video_transcript("youtube", "https://www.youtube.com/watch?v=dQw4w9WgXcQ")
```

## Xiaohongshu (RedNote) 21-API Production Cookbooks

- [Xiaohongshu API Overview & 21 Sync Endpoints](https://everyinfra.com/en/xiaohongshu-api?ref=d1-xhs-wf-b1)
- [Search API: Filters, Sort & Cursor Pagination](https://everyinfra.com/en/blog/xiaohongshu-search-api-filters-sort-pagination?ref=d1-xhs-wf-b1)
- [Batch Comments Export (`comments_batch`) Guide](https://everyinfra.com/en/blog/xiaohongshu-comments-batch-export-api-guide?ref=d1-xhs-wf-b1)
- [Pugongying Influencer & Creator Screening API](https://everyinfra.com/en/blog/xiaohongshu-pugongying-influencer-creator-api?ref=d1-xhs-wf-b1)
- [Brand Sentiment & Hashtag Monitoring API](https://everyinfra.com/en/blog/xiaohongshu-brand-sentiment-hashtag-monitoring-api?ref=d1-xhs-wf-b1)
- [E-Commerce Product Search & Buyer Reviews API](https://everyinfra.com/en/blog/xiaohongshu-ecommerce-product-search-reviews-api?ref=d1-xhs-wf-b1)

## Links

- Documentation: [everyinfra.com/en/docs](https://everyinfra.com/en/docs?ref=d1-li-docs-b1) · Pricing: [everyinfra.com/en/pricing](https://everyinfra.com/en/pricing?ref=d1-li-price-b1) · Remote MCP: [everyinfra.com/en/mcp-server](https://everyinfra.com/en/mcp-server?ref=d1-li-mcp-b1)


## Machine-Readable Docs & New Endpoints
- MCP Server Spec (Markdown): https://everyinfra.com/en/mcp-server.md (Remote MCP: `https://api.everyinfra.com/mcp`)
- Google Jobs API: https://everyinfra.com/en/google-jobs-api | Instagram Transcript: https://everyinfra.com/en/instagram-api/post_transcript | Google Maps Reviews: https://everyinfra.com/en/google-maps-reviews-api
- Billing: Pure pay-as-you-go USD from $0.56/1K. Failed synchronous calls are not charged.

---

Maintained by **EveryInfra LLC** · [Documentation](https://everyinfra.com/en/docs?ref=d1-llama-0102) · [Remote MCP](https://everyinfra.com/en/mcp-server?ref=d1-llama-0102) · [Pricing (USD)](https://everyinfra.com/en/pricing?ref=d1-llama-0102)
