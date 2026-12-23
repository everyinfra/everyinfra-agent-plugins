# strands-everyinfra

Official **AWS Strands Agents SDK (`@strands.tool`)** integration for [EveryInfra](https://everyinfra.com/en/docs?utm_source=pypi&utm_medium=sdk&utm_campaign=d1-strands&arm=b1) — one Bearer API key for **145 platforms (1,274 structured public data APIs)**, **17 live web search & Markdown crawl tools** (`$0.69/1K`, Google Custom Search JSON API replacement), **31 live X/Twitter endpoints** (`$0.56–$0.79/1K`, TwitterAPI.io HTTP 410 replacement), and **9 per-platform video transcript endpoints** (`$0.56/1K` captions; `$2.50/1K min` ASR).

Billed pay-as-you-go in USD from `$0.56/1K` calls with per-key USD spend caps and RPM limits.

## Quickstart

```python
from strands import Agent
from strands_everyinfra import create_everyinfra_strands_tools

agent = Agent(tools=create_everyinfra_strands_tools())
agent("Find the latest X posts and web coverage comparing structured web data APIs.")
```

## Links

- API Docs: https://everyinfra.com/en/docs?utm_source=pypi&utm_medium=sdk&utm_campaign=d1-strands&arm=b1
- Console & API Keys: https://everyinfra.com/app?utm_source=pypi&utm_medium=sdk&utm_campaign=d1-strands&arm=b1&ui_locales=en
- Pricing: https://everyinfra.com/en/pricing?utm_source=pypi&utm_medium=sdk&utm_campaign=d1-strands&arm=b1

## Direct REST / `curl` & Agent Auth

- Platform data (145 platforms, 1,274 APIs; 1688 slug is `alibaba1688`): `POST https://api.everyinfra.com/api/v1/social`
- Web search, read, map & crawl (17 tools): `POST https://api.everyinfra.com/api/v1/search`
- Free compact catalog (no key): https://api.everyinfra.com/api/v1/social/catalog?compact=1
- Autonomous agent API key guide: https://everyinfra.com/auth.md
