# strands-everyinfra

Official **AWS Strands Agents SDK (`@strands.tool`)** integration for [EveryInfra](https://everyinfra.com/en/docs?ref=d1-strands-b1) — one Bearer API key for **138 platforms (1,142 structured public data APIs)**, **17 live web search & Markdown crawl tools** (`$0.69/1K`, Google Custom Search JSON API replacement), **31 live X/Twitter endpoints** (`$0.56–$0.79/1K`, TwitterAPI.io HTTP 410 replacement), and **9 per-platform video transcript endpoints** (`$0.56/1K` captions; `$2.50/1K min` ASR).

Billed pay-as-you-go in USD from `$0.56/1K` calls with per-key USD spend caps and RPM limits.

## Quickstart

```python
from strands import Agent
from strands_everyinfra import create_everyinfra_strands_tools

agent = Agent(tools=create_everyinfra_strands_tools())
agent("Find the latest X posts and web coverage comparing structured web data APIs.")
```

## Links

- API Docs: https://everyinfra.com/en/docs?ref=d1-strands-b1
- Console & API Keys: https://everyinfra.com/app?ref=d1-strands-b1
- Pricing: https://everyinfra.com/en/pricing?ref=d1-strands-b1
