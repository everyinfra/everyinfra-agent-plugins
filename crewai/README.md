# crewai-everyinfra

[![n8n Verified Node Partner](https://img.shields.io/badge/n8n-Verified%20Node%20Partner-FF6D5A?logo=n8n&logoColor=white)](https://badges.n8n.io/954ad268-fdc3-4491-8810-1a9c19dab55f) [![EveryInfra MCP Server](https://glama.ai/mcp/servers/everyinfra/everyinfra-agent-plugins/badges/score.svg)](https://glama.ai/mcp/servers/everyinfra/everyinfra-agent-plugins)

> **Stateless Read-Only Remote MCP**: `https://api.everyinfra.com/mcp` (`10` meta-tools, `9/10 readOnlyHint: true`, `10/10 destructiveHint: false`) · **Docs**: [everyinfra.com/en/mcp-server](https://everyinfra.com/en/mcp-server?ref=d1-crewai-0102) · **Billing**: Pure USD from `$0.56/1K` — **Failed synchronous calls are not charged.**

Official [CrewAI](https://www.crewai.com/) tools for [EveryInfra](https://everyinfra.com/en/docs?ref=d1-crew-readme-b1).

Equip your CrewAI multi-agent crews with **1,914 structured data APIs across 184 platforms**, **`EveryInfraWebCrawlerTool`** (drop-in `$0.69/1K` replacement for Firecrawl v1 HTTP 410 `read`/`map`/`crawl`), **21 sync Xiaohongshu (RedNote) endpoints**, **platform-native video transcripts across 9 platforms**, and **17 live web search tools** behind one API key — pay-as-you-go USD from **$0.56 / 1K calls** with per-key USD spend caps and RPM limits.

## Install

```bash
pip install crewai-everyinfra
export EVERYINFRA_API_KEY="ei_..."
```

Get your API key at [everyinfra.com/app](https://everyinfra.com/app?ref=d1-crew-install-b1).

## Quick Start

```python
from crewai_everyinfra import get_everyinfra_tools, EveryInfraWebCrawlerTool, EveryInfraXiaohongshuTool

# Attach all 6 tools to any CrewAI Agent:
tools = get_everyinfra_tools()

# Drop-in replacement for Firecrawl v1 HTTP 410 (/v1/scrape, /v1/map, /v1/crawl — $0.69/1K):
crawler = EveryInfraWebCrawlerTool()
markdown = crawler.run(url="https://everyinfra.com/en/docs", mode="read")
site_map = crawler.run(url="https://everyinfra.com", mode="map", num=20)

# Or call Xiaohongshu (RedNote) 6 high-demand sync workflows directly:
xhs = EveryInfraXiaohongshuTool()
notes = xhs.run(scenario="search", keyword="露营装备")
creators = xhs.run(scenario="pgy_content_square", keyword="美妆测评")
```

## Xiaohongshu (RedNote) 21-API Production Cookbooks

- [Xiaohongshu API Overview & 21 Sync Endpoints](https://everyinfra.com/en/xiaohongshu-api?ref=d1-xhs-wf-b1)
- [Search API: Filters, Sort & Cursor Pagination](https://everyinfra.com/en/blog/xiaohongshu-search-api-filters-sort-pagination?ref=d1-xhs-wf-b1)
- [Batch Comments Export (`comments_batch`) Guide](https://everyinfra.com/en/blog/xiaohongshu-comments-batch-export-api-guide?ref=d1-xhs-wf-b1)
- [Pugongying Influencer & Creator Screening API](https://everyinfra.com/en/blog/xiaohongshu-pugongying-influencer-creator-api?ref=d1-xhs-wf-b1)
- [Brand Sentiment & Hashtag Monitoring API](https://everyinfra.com/en/blog/xiaohongshu-brand-sentiment-hashtag-monitoring-api?ref=d1-xhs-wf-b1)
- [E-Commerce Product Search & Buyer Reviews API](https://everyinfra.com/en/blog/xiaohongshu-ecommerce-product-search-reviews-api?ref=d1-xhs-wf-b1)

## Links

- Documentation: [everyinfra.com/en/docs](https://everyinfra.com/en/docs?ref=d1-crew-docs-b1) · Pricing: [everyinfra.com/en/pricing](https://everyinfra.com/en/pricing?ref=d1-crew-price-b1) · Remote MCP: [everyinfra.com/en/mcp-server](https://everyinfra.com/en/mcp-server?ref=d1-crew-mcp-b1)


## Machine-Readable Docs & New Endpoints
- MCP Server Spec (Markdown): https://everyinfra.com/en/mcp-server.md (Remote MCP: `https://api.everyinfra.com/mcp`)
- Google Jobs API: https://everyinfra.com/en/google-jobs-api | Instagram Transcript: https://everyinfra.com/en/instagram-api/post_transcript | Google Maps Reviews: https://everyinfra.com/en/google-maps-reviews-api
- Billing: Pure pay-as-you-go USD from $0.56/1K. Failed synchronous calls are not charged.

---

Maintained by **EveryInfra LLC** · [Documentation](https://everyinfra.com/en/docs?ref=d1-crewai-0102) · [Remote MCP](https://everyinfra.com/en/mcp-server?ref=d1-crewai-0102) · [Pricing (USD)](https://everyinfra.com/en/pricing?ref=d1-crewai-0102)
