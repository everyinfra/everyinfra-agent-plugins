# `pydantic-ai-everyinfra` — Official PydanticAI Tools for EveryInfra

[![Official Chrome Extension](https://img.shields.io/badge/Chrome_Extension-Page_Data_to_JSON_%26_MCP-4285F4?style=flat-square&logo=googlechrome&logoColor=white)](https://chromewebstore.google.com/detail/gnmkblkcbedikacekhcbjklafgdifknk)

Official async [PydanticAI](https://ai.pydantic.dev) tools for [EveryInfra](https://everyinfra.com/en/docs?utm_source=pypi&utm_medium=sdk&utm_campaign=d1-pydantic-ai&arm=b1):

- **139 structured public-data platforms (1,151 APIs)**: TikTok, TikTok Shop, YouTube, Xiaohongshu (RedNote), Douyin, Instagram, Amazon, Shopee, Pinduoduo, 1688, X (Twitter), Reddit, LinkedIn, Google Maps, and ChatGPT/Perplexity citations.
- **17 live web search & Markdown crawl tools (`$0.69/1K`)**: `web`, `deep`, `news`, `forum`, `scholar`, `shopping`, `places`, `semantic`, `crosscheck`, plus Firecrawl v1 HTTP 410 drop-in `read`, `map`, and `crawl`.
- **9 platform-native video transcript endpoints**: `youtube/transcript`, `tiktok/transcript`, `douyin/transcript`, `bilibili/subtitles`, `twitter/video_transcript`, `reddit/post_transcript`, `facebook/post_transcript`, `linkedin/transcript`, `youku/transcript` (`$0.56/1K` native captions; `$2.50/1K min` long-video ASR).
- **Production defaults**: async `httpx`, flat top-level parameters, automatic `Idempotency-Key`, `429/502/503/504` exponential backoff, and automatic async `job_id` polling. Pay-as-you-go USD from `$0.56/1K` with per-key spend caps and RPM limits.

## Installation

```bash
pip install pydantic-ai-everyinfra
```

Set your API key (create one at [everyinfra.com/app](https://everyinfra.com/app?utm_source=pypi&utm_medium=sdk&utm_campaign=d1-pydantic-ai&arm=b1)):

```bash
export EVERYINFRA_API_KEY="ei_..."
```

## Quick Start

```python
from pydantic_ai import Agent
from pydantic_ai_everyinfra import everyinfra_tools

agent = Agent(
    "openai:gpt-5-mini",
    tools=everyinfra_tools(),
)

result = agent.run_sync(
    "Search Xiaohongshu for trending camping gear and summarize the top 3 themes."
)
print(result.output)
```

## Individual Tools

```python
from pydantic_ai import Agent
from pydantic_ai_everyinfra import (
    everyinfra_search_tool,
    everyinfra_web_reader_tool,
    everyinfra_data_tool,
    everyinfra_video_transcript_tool,
    everyinfra_catalog_tool,
)

agent = Agent(
    "anthropic:claude-sonnet-4-5",
    tools=[
        everyinfra_web_reader_tool(),
        everyinfra_video_transcript_tool(),
        everyinfra_data_tool(),
        everyinfra_search_tool(),
        everyinfra_catalog_tool(),
    ],
)
```

## Links

- **Get an API Key**: [everyinfra.com/app](https://everyinfra.com/app?utm_source=pypi&utm_medium=sdk&utm_campaign=d1-pydantic-ai&arm=b1)
- **Full API Documentation (139 Platforms / 1,151 APIs)**: [everyinfra.com/en/docs](https://everyinfra.com/en/docs?utm_source=pypi&utm_medium=sdk&utm_campaign=d1-pydantic-ai&arm=b1)
- **Transparent USD Pricing**: [everyinfra.com/en/pricing](https://everyinfra.com/en/pricing?utm_source=pypi&utm_medium=sdk&utm_campaign=d1-pydantic-ai&arm=b1)
- **Remote MCP Server**: [everyinfra.com/en/mcp-server](https://everyinfra.com/en/mcp-server?utm_source=pypi&utm_medium=sdk&utm_campaign=d1-pydantic-ai&arm=b1)
