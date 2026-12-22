# semantic-kernel-everyinfra

Official **Microsoft Semantic Kernel** (`@kernel_function`) plugin for [EveryInfra](https://everyinfra.com/en/docs?utm_source=pypi&utm_medium=sdk&utm_campaign=d1-sk&arm=b1) — one Bearer API key for **145 platforms (1,274 structured public data APIs)**, **17 live web search & Markdown crawl tools** (`$0.69/1K`, drop-in replacement for Google Custom Search JSON API), and **9 per-platform video transcript endpoints** (`$0.56/1K` native captions, `$2.50/1K min` long-video ASR).

Billed pay-as-you-go in USD from `$0.56/1K` calls with per-key USD spend caps and RPM limits — no monthly commitment, no local browser or cookies required.

## Install

```bash
pip install semantic-kernel httpx
# Or install directly from this directory:
pip install ./semantic-kernel
```

Set your API key ([create one in the console](https://everyinfra.com/app?utm_source=pypi&utm_medium=sdk&utm_campaign=d1-sk&arm=b1&ui_locales=en)):

```bash
export EVERYINFRA_API_KEY="ei_live_..."
```

## Quickstart

```python
import asyncio
from semantic_kernel import Kernel
from semantic_kernel_everyinfra import EveryInfraPlugin

async def main():
    kernel = Kernel()
    kernel.add_plugin(EveryInfraPlugin(), plugin_name="everyinfra")

    result = await kernel.invoke(
        plugin_name="everyinfra",
        function_name="web_search",
        query="enterprise AI agent benchmarks 2026",
    )
    print(result)

asyncio.run(main())
```

## Included `@kernel_function`s (5 Async Functions)

| Function | Purpose |
|---|---|
| `everyinfra.web_search` | Live `web`, `news`, `forum`, `scholar`, `shopping`, `semantic`, `deep`, `crosscheck` search (`$0.69/1K`) |
| `everyinfra.web_reader` | Clean Markdown `read`, sitemap `map`, or multi-page `crawl` |
| `everyinfra.social_data` | Structured public data across 145 platforms / 1,274 APIs |
| `everyinfra.video_transcript` | Per-platform transcripts for `youtube`, `tiktok`, `douyin`, `bilibili`, `twitter`, `reddit`, `facebook`, `linkedin`, `youku` |
| `everyinfra.xiaohongshu_search` | Cookie-free Xiaohongshu (RedNote) public note search |

## Links

- API Docs: https://everyinfra.com/en/docs?utm_source=pypi&utm_medium=sdk&utm_campaign=d1-sk&arm=b1
- Pricing: https://everyinfra.com/en/pricing?utm_source=pypi&utm_medium=sdk&utm_campaign=d1-sk&arm=b1
- Console & API Keys: https://everyinfra.com/app?utm_source=pypi&utm_medium=sdk&utm_campaign=d1-sk&arm=b1&ui_locales=en
- Official MCP Server: https://everyinfra.com/en/mcp-server?utm_source=pypi&utm_medium=sdk&utm_campaign=d1-sk&arm=b1
