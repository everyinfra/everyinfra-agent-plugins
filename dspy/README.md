# dspy-everyinfra

Official **Stanford DSPy (`dspy.Tool` + `dspy.Retrieve`)** integration for [EveryInfra](https://everyinfra.com/en/docs?utm_source=pypi&utm_medium=sdk&utm_campaign=d1-dspy&arm=b1) — one Bearer API key for **156 platforms (1,595 structured public data APIs)**, **17 live web search & Markdown crawl tools** (`$0.69/1K`, Google Custom Search JSON API replacement), **31 live X/Twitter endpoints** (`$0.56–$0.79/1K`, TwitterAPI.io HTTP 410 replacement), and **9 per-platform video transcript endpoints** (`$0.56/1K` captions; `$2.50/1K min` ASR).

Billed pay-as-you-go in USD from `$0.56/1K` calls with per-key USD spend caps and RPM limits.

## Quickstart

```python
import dspy
from dspy_everyinfra import EveryInfraRM, create_everyinfra_dspy_tools

# 1. ReAct agent with 5 live EveryInfra tools
react = dspy.ReAct("question -> answer", tools=create_everyinfra_dspy_tools())

# 2. Or live web RAG retriever
rm = EveryInfraRM(tool="web", k=5)
passages = rm("best structured web data API for AI agents").passages
```

## Links

- API Docs: https://everyinfra.com/en/docs?utm_source=pypi&utm_medium=sdk&utm_campaign=d1-dspy&arm=b1
- Console & API Keys: https://everyinfra.com/app?utm_source=pypi&utm_medium=sdk&utm_campaign=d1-dspy&arm=b1&ui_locales=en
- Pricing: https://everyinfra.com/en/pricing?utm_source=pypi&utm_medium=sdk&utm_campaign=d1-dspy&arm=b1

## Direct REST / `curl` & Agent Auth

- Platform data (156 platforms, 1,595 APIs; 1688 slug is `alibaba1688`): `POST https://api.everyinfra.com/api/v1/social`
- Web search, read, map & crawl (17 tools): `POST https://api.everyinfra.com/api/v1/search`
- Free compact catalog (no key): https://api.everyinfra.com/api/v1/social/catalog?compact=1
- No-signup instant Bearer API key (from `$10 USD`): https://everyinfra.com/en/prepaid?ref=d1-payfirst-dspy-b1 (or `POST /api/v1/prepaid-keys` via https://everyinfra.com/auth.md)
- Autonomous agent API key guide: https://everyinfra.com/auth.md
