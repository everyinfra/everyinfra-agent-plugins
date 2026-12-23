# google-adk-everyinfra

Official **Google Agent Development Kit (`google-adk`)** async tools for [EveryInfra](https://everyinfra.com/en/docs?utm_source=pypi&utm_medium=sdk&utm_campaign=d1-gadk&arm=b1) — one Bearer API key for **156 platforms (1,595 structured public data APIs)**, **17 live web search & Markdown crawl tools** (`$0.69/1K`, Google Custom Search JSON API replacement), **31 live X/Twitter endpoints** (`$0.56–$0.79/1K`, TwitterAPI.io HTTP 410 replacement), and **9 per-platform video transcript endpoints** (`$0.56/1K` native captions, `$2.50/1K min` long-video ASR).

Billed pay-as-you-go in USD from `$0.56/1K` calls with per-key USD spend caps and RPM limits.

## Quickstart

```python
from google.adk.agents import Agent
from google_adk_everyinfra import create_everyinfra_adk_tools

root_agent = Agent(
    name="everyinfra_research_agent",
    model="gemini-2.5-flash",
    instruction="Use EveryInfra tools for live web search, X/Twitter posts, video transcripts, and structured social/ecommerce data.",
    tools=create_everyinfra_adk_tools(),
)
```

## Links

- API Docs: https://everyinfra.com/en/docs?utm_source=pypi&utm_medium=sdk&utm_campaign=d1-gadk&arm=b1
- Console & API Keys: https://everyinfra.com/app?utm_source=pypi&utm_medium=sdk&utm_campaign=d1-gadk&arm=b1&ui_locales=en
- Pricing: https://everyinfra.com/en/pricing?utm_source=pypi&utm_medium=sdk&utm_campaign=d1-gadk&arm=b1
