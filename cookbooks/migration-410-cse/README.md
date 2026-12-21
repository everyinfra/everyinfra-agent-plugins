# Zero-Downtime Migration Cookbook: TwitterAPI.io (HTTP 410) & Google Custom Search JSON API (Jan 1, 2027 EOL)

Production drop-in examples for **LangGraph** and **PydanticAI** replacing two sunsetting APIs with a single [EveryInfra](https://everyinfra.com/en/docs?ref=d1-mig-cook-b1) Bearer API key — pay-as-you-go in USD with per-key spend caps and RPM limits, zero monthly commitment, and no cookies or local browsers.

## Endpoint Mapping

| Deprecated API | Status | EveryInfra Drop-In (`POST https://api.everyinfra.com`) | Price (USD) |
|---|---|---|---|
| `twitterapi.io` Advanced Search | Permanently shutdown (`HTTP 410`, Dec 19, 2026) | `POST /api/v1/social` `{"platform":"twitter","action":"search","params":{"keyword":"..."}}` | `$0.79/1K` (20 rows/call) |
| `twitterapi.io` User Timeline | Permanently shutdown (`HTTP 410`) | `POST /api/v1/social` `{"platform":"twitter","action":"user_posts","params":{"username":"..."}}` | `$0.56/1K` (20 rows/call) |
| `twitterapi.io` Profile / Replies / Transcript | Permanently shutdown (`HTTP 410`) | `twitter/profile` (`$0.56/1K`), `twitter/comments` (`$0.56/1K`), `twitter/video_transcript` (`$0.96/1K`) — 31 live endpoints | `$0.56–$0.96/1K` |
| Google Custom Search JSON API (`customsearch/v1`) | Sunset Jan 1, 2027 | `POST /api/v1/search` `{"tool":"web","params":{"q":"...","num":10}}` (17 tools: `web`, `news`, `forum`, `scholar`, `read`, `crawl`) | `$0.69/1K` |

## Files

- `langgraph_migration_agent.py`: LangGraph / LangChain `@tool` drop-in wrappers + `StateGraph` router returning legacy `TwitterAPI.io` (`{status, tweets}`) and Google CSE (`{kind, items}`) payloads.
- `pydantic_ai_migration_agent.py`: Async `pydantic-ai` `Agent` toolset with `httpx.AsyncClient`, automatic `Idempotency-Key`, and `429/502/503/504` exponential backoff.
- `test_migration_cookbooks.py`: 6 mocked unit tests verifying both frameworks end-to-end with zero network calls.

## Links

- X / Twitter API Reference (31 endpoints): https://everyinfra.com/en/twitter-api?ref=d1-mig-cook-b1
- Search & Crawl Docs (17 tools): https://everyinfra.com/en/docs?ref=d1-mig-cook-b1
- Create API Key: https://everyinfra.com/app?ref=d1-mig-cook-b1
