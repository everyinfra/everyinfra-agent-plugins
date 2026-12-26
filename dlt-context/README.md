# EveryInfra Context Pack for `dlt` / dltHub

Ready-to-use `AGENT.md`, `SKILL.md`, typed Python `dlt` source factories, runnable DuckDB pipeline examples, and 100% offline mocked tests for loading structured public web data from **EveryInfra** (**176 platforms / 1,818 APIs / 11 categories + 17 AI search tools**) into any `dlt` destination (`duckdb`, `postgres`, `bigquery`, `snowflake`, `filesystem`).

- **Docs**: [everyinfra.com/en/docs](https://everyinfra.com/en/docs?ref=d1-dlthub-ctx-b1)
- **Agent Auth Guide**: [everyinfra.com/auth.md](https://everyinfra.com/auth.md)
- **Live Compact Catalog (No Key)**: `GET https://api.everyinfra.com/api/v1/social/catalog?compact=1`
- **Remote MCP Server**: `https://api.everyinfra.com/mcp`
- **Get API Key**: [Console](https://everyinfra.com/app?ref=d1-dlthub-ctx-b1&ui_locales=en) · [Instant $10 Prepaid Key](https://everyinfra.com/en/prepaid?ref=d1-dlthub-ctx-b1)

## Featured 6 Sources Included

| Platform | Factory | Verified Live Endpoints | Pricing (USD / 1K) | Example Pipeline |
|---|---|---|---|---|
| **Wildberries** | `wildberries_source` | `product_detail`, `seller_info`, `reviews`, `questions` (4 sync) | `$0.83–$4.83` | `examples/wildberries_pipeline.py` |
| **Coupang (KR+TW)** | `coupang_source` | `product_detail`, `search`, `best_sellers`, `category_products`, `ranking` (5 sync) | `$2.44–$29.76` | `examples/coupang_pipeline.py` |
| **TikTok Shop** | `tiktok_shop_source` | 9 `shop_*` actions on `platform="tiktok"` | `$0.56–$0.81` | `examples/tiktok_shop_pipeline.py` |
| **Xiaohongshu** | `xiaohongshu_source` | 23 sync endpoints (`search`, `comments_batch`, `product_search`, `pgy_content_square`, ...) | `$5.56–$16.67` | `examples/xiaohongshu_pipeline.py` |
| **Amazon** | `amazon_source` | 20 sync endpoints (`search`, `profile`, `reviews`, `bestsellers`, `deals`, ...) | `$0.56–$16.67` | `examples/amazon_pipeline.py` |
| **Keeta (HK + 5 GCC)** | `keeta_source` | `restaurants` across `hk`, `sa`, `ae`, `qa`, `kw`, `bh` only | `$30.00` | `examples/keeta_pipeline.py` |

Plus `everyinfra_social_source(platform, action, params)` for all remaining 165 platforms (1,818 capabilities total). Pay-as-you-go USD with per-key spend caps and RPM limits.

## Quick Start

```bash
cp dlt-context/examples/secrets.toml.example .dlt/secrets.toml
# Fill in your EveryInfra API key, or export EVERYINFRA_API_KEY=...
uv run --with dlt --with duckdb --with httpx python dlt-context/examples/wildberries_pipeline.py
```

## Run Offline Unit Tests (Zero Network Required)

```bash
uv run --with dlt --with duckdb --with httpx --with pytest pytest -q dlt-context/test_everyinfra_dlt_sources.py
```
