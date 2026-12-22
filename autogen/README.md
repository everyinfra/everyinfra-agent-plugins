# autogen-everyinfra

Official **Microsoft AutoGen (`autogen-core` / `autogen-agentchat`)** async tools for [EveryInfra](https://everyinfra.com/en/docs?utm_source=pypi&utm_medium=sdk&utm_campaign=d1-autogen&arm=b1) — one Bearer API key for **139 platforms (1,151 structured public data APIs)**, **17 live web search & Markdown crawl tools** (`$0.69/1K`, drop-in replacement for Google Custom Search JSON API), and **9 per-platform video transcript endpoints** (`$0.56/1K` native captions, `$2.50/1K min` long-video ASR).

Billed pay-as-you-go in USD from `$0.56/1K` calls with per-key USD spend caps and RPM limits — no monthly commitment, no local browser or cookies required.

## Install

```bash
pip install autogen-core httpx
# Or install directly from this directory:
pip install ./autogen
```

Set your API key ([create one in the console](https://everyinfra.com/app?utm_source=pypi&utm_medium=sdk&utm_campaign=d1-autogen&arm=b1)):

```bash
export EVERYINFRA_API_KEY="ei_live_..."
```

## Quickstart

```python
from autogen_agentchat.agents import AssistantAgent
from autogen_ext.models.openai import OpenAIChatCompletionClient
from autogen_everyinfra import create_everyinfra_autogen_tools

tools = create_everyinfra_autogen_tools()

agent = AssistantAgent(
    name="research_agent",
    model_client=OpenAIChatCompletionClient(model="gpt-4o-mini"),
    tools=tools,
)
```

## Included `FunctionTool`s (5 Async Tools)

| Tool | Purpose |
|---|---|
| `everyinfra_web_search` | Live `web`, `news`, `forum`, `scholar`, `shopping`, `semantic`, `deep`, `crosscheck` search (`$0.69/1K`) |
| `everyinfra_web_reader` | Clean Markdown `read`, sitemap `map`, or multi-page `crawl` |
| `everyinfra_social_data` | Structured public data across 139 platforms / 1,151 APIs |
| `everyinfra_video_transcript` | Per-platform transcripts for `youtube`, `tiktok`, `douyin`, `bilibili`, `twitter`, `reddit`, `facebook`, `linkedin`, `youku` |
| `everyinfra_xiaohongshu_search` | Cookie-free Xiaohongshu (RedNote) public note search |

## Links

- API Docs: https://everyinfra.com/en/docs?utm_source=pypi&utm_medium=sdk&utm_campaign=d1-autogen&arm=b1
- Pricing: https://everyinfra.com/en/pricing?utm_source=pypi&utm_medium=sdk&utm_campaign=d1-autogen&arm=b1
- Console & API Keys: https://everyinfra.com/app?utm_source=pypi&utm_medium=sdk&utm_campaign=d1-autogen&arm=b1
- Official MCP Server: https://everyinfra.com/en/mcp-server?utm_source=pypi&utm_medium=sdk&utm_campaign=d1-autogen&arm=b1
