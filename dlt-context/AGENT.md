# EveryInfra — dltHub AI Context (`AGENT.md`)

Use this context when a user asks a coding agent (Claude Code, Cursor, Codex, Copilot, Continue) to build a **`dlt` (data load tool)** Python pipeline that extracts public marketplace, social media, or local delivery data into DuckDB, PostgreSQL, BigQuery, Snowflake, or Parquet/S3 via **EveryInfra**.

## Surface Summary (Verified Live Catalog)

- **Gateway**: `POST https://api.everyinfra.com/api/v1/social` (176 public web platforms, 1,820 structured APIs across 11 categories) + `POST https://api.everyinfra.com/api/v1/search` (17 AI web search / read / map / crawl tools).
- **No-key discovery**: `GET https://api.everyinfra.com/api/v1/social/catalog?compact=1` returns all 176 platform slugs, action names, required/optional parameters, and live USD pricing.
- **Auth**: `Authorization: Bearer $EVERYINFRA_API_KEY` (stored in `.dlt/secrets.toml` under `[sources.everyinfra]` or env `EVERYINFRA_API_KEY`; never hardcode keys).
- **Onboarding**: Read `https://everyinfra.com/auth.md` or create a key at `https://everyinfra.com/app?ref=d1-dlthub-ctx-b1&ui_locales=en` (instant prepaid key: `https://everyinfra.com/en/prepaid?ref=d1-dlthub-ctx-b1`).
- **Billing**: Pay-as-you-go USD from `$0.56/1K` with per-key USD spend caps and RPM limits.
- **Resilience**: Always send `Idempotency-Key: dlt-<uuid>`, retry `429`/`503` with exponential backoff using the exact same `Idempotency-Key`, and poll `GET /api/v1/jobs/{job_id}` on HTTP `202`.

## Verified High-Priority Platform Schemas (6 Featured Sources)

| Source Factory | API `platform` | Verified `action`s & Required Params | Live Price (USD / 1K) | Key Notes |
|---|---|---|---|---|
| `wildberries_source` | `wildberries` | `product_detail` (`product_id`), `seller_info` (`seller_id`), `reviews` (`product_id`), `questions` (`product_id`) | `$0.83–$4.83` | Public catalog, reviews, Q&A & seller legal info without seller portal tokens |
| `coupang_source` | `coupang` | `product_detail` (`product_id`), `search` (`keyword`), `best_sellers` (`[]`), `category_products` (`category_id`), `ranking` (`[]`) | `$2.44–$29.76` | Korea (KR) & Taiwan (TW) products without Coupang Partners approval |
| `tiktok_shop_source` | `tiktok` | `shop_search` (`keyword`), `shop_product_detail` (`product_id`), `shop_product_reviews` (`product_id`), `shop_hot_products` (`[]`), `shop_products` (`shop_id`), `shop_creator` (`username`), `shop_category_products` (`category_id`), `shop_categories` (`[]`), `shop_resolve_store` (`url`) | `$0.56–$0.81` | **Important**: `platform` is `"tiktok"` (not `"tiktok_shop"`); pass optional `country` (`US`/`UK`/`SG`/`MY`) |
| `xiaohongshu_source` | `xiaohongshu` | `search` (`keyword`), `note` (`url`), `comments` (`url`), `comments_batch` (`urls`), `product_search` (`keyword`), `product_detail` (`product_id`), `reviews` (`product_id`), `pgy_content_square` (`keyword`), `transcript` (`url`) + 14 more | `$5.56–$16.67` | All 23 endpoints are synchronous JSON; supports `page_token` cursor |
| `amazon_source` | `amazon` | `search` (`keyword`), `profile` (`url`), `reviews` (`url`), `bestsellers` (`keyword`), `deals` (`[]`), `product_offers` (`url`), `product_stock` (`url`), `seller_products` (`seller_id`) + 12 more | `$0.56–$16.67` (`ranked_keywords` `$280`) | No PA-API affiliate sales threshold |
| `keeta_source` | `keeta` | `restaurants` (`[]`, opt `region`, `language`, `lat`, `lng`, `page_token`) | `$30.00` | **Strict region allowlist**: Hong Kong (`hk`) + 5 GCC markets (`sa`, `ae`, `qa`, `kw`, `bh`) ONLY. Reject any unsupported country code before sending requests. |

## Agent Workflow Rules

1. **Always check live schemas before inventing actions**: Call `GET https://api.everyinfra.com/api/v1/social/catalog?compact=1` if the user asks for any platform beyond the 6 above (note: 1688 slug is `alibaba1688`).
2. **Never hardcode secrets**: Read `EVERYINFRA_API_KEY` from `.dlt/secrets.toml` or environment variables.
3. **Pagination**: Read `next_page_token` from the JSON response and pass it back verbatim as `params.page_token` while keeping all other parameters identical.
4. **Testing**: Always write offline mocked unit tests using `httpx.MockTransport` (blocking real network sockets) before running a live load.
