# everyinfra-haystack

Official [Haystack 2.0](https://haystack.deepset.ai/) integration for [EveryInfra](https://everyinfra.com/en/docs?ref=d1-haystack-b1) — giving your RAG pipelines and AI agents structured data ingestion across **127+ platforms (1,080 endpoints)**, **`EveryInfraWebCrawler`** (drop-in `$0.69/1K` replacement for Firecrawl v1 HTTP 410 `read`/`map`/`crawl`), **17 web search tools**, and **9 per-platform video transcript fetchers** behind one API key.

- **Pay-as-you-go USD pricing**: starting from `$0.56/1K` calls (native video captions `$0.56/1K`, long-video ASR `$2.50/1K min`), with per-key USD spend caps and RPM limits.
- **Built for production pipelines**: automatic `Idempotency-Key` headers, exponential backoff on `429`/`503`, and automatic `202` async job polling.
- **Get an API key**: [https://everyinfra.com/app?ref=d1-haystack-b1](https://everyinfra.com/app?ref=d1-haystack-b1)
- **Full API docs & pricing**: [Docs](https://everyinfra.com/en/docs?ref=d1-haystack-b1) · [Pricing](https://everyinfra.com/en/pricing?ref=d1-haystack-b1)

## Installation

```bash
pip install everyinfra-haystack
```

Export your API key:

```bash
export EVERYINFRA_API_KEY="ei_live_..."
```

## Components

| Component | Description |
|---|---|
| `EveryInfraDataFetcher` | Calls `POST /api/v1/social/{platform}/{action}` across 127+ platforms (TikTok, YouTube, Xiaohongshu, Pinduoduo, Amazon, Instagram, Reddit, LinkedIn, Trustpilot, G2, Google Maps, and more) and returns Haystack `Document` objects. |
| `EveryInfraWebCrawler` | Drop-in `$0.69/1K` replacement for Firecrawl v1 HTTP 410 (`read` / `scrape`, `map`, `crawl`) returning clean Markdown Haystack `Document` objects + `links`. |
| `EveryInfraWebSearch` | Calls `POST /api/v1/search` across 17 search tools (`web`, `read`, `map`, `crawl`, `news`, `scholar`, `forum`, `shopping`, `places`, `deep`, `crosscheck`, `harvest`, etc.) and returns `Document` objects + `links`. |
| `EveryInfraTranscriptFetcher` | Extracts per-platform vertical video transcripts across 9 supported platforms (`youtube`, `tiktok`, `douyin`, `bilibili`, `facebook`, `linkedin`, `reddit`, `twitter`, `youku`) as `Document` objects ready for chunking and embedding. |

## Quickstart

### 1. Structured platform data ingestion

```python
from everyinfra_haystack import EveryInfraDataFetcher

fetcher = EveryInfraDataFetcher(platform="xiaohongshu", action="search", max_items=10)
result = fetcher.run(params={"keyword": "skincare serum"})

for doc in result["documents"]:
    print(doc.meta.get("url"), doc.content[:120])
```

### 2. Web search inside a Haystack Pipeline

```python
from haystack import Pipeline
from everyinfra_haystack import EveryInfraWebSearch

pipe = Pipeline()
pipe.add_component("search", EveryInfraWebSearch(tool="web", top_k=5))

output = pipe.run({"search": {"query": "Haystack 2.0 RAG pipeline best practices"}})
print(output["search"]["links"])
```

### 3. Per-platform video transcript ingestion

```python
from everyinfra_haystack import EveryInfraTranscriptFetcher

transcript_fetcher = EveryInfraTranscriptFetcher(platform="youtube")
output = transcript_fetcher.run(url="https://www.youtube.com/watch?v=k8MffCphXJY")
print(output["documents"][0].content[:300])
```

## License

MIT
