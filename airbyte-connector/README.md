# EveryInfra Airbyte Declarative Source Connector (`source-everyinfra`)

Manifest-only Airbyte Connector Builder source for [EveryInfra](https://everyinfra.com/en/docs?ref=d1-airbyte-b1) — sync structured public data across **126+ platforms (954 APIs)** and **17 web search tools** directly into Snowflake, BigQuery, Postgres, ClickHouse, or vector databases.

- **Pricing**: Pay-as-you-go USD from `$0.56/1K` calls with per-key USD spend caps and RPM limits ([Pricing](https://everyinfra.com/en/pricing?ref=d1-airbyte-b1)).
- **API Key**: Create one at [https://everyinfra.com/app?ref=d1-airbyte-b1](https://everyinfra.com/app?ref=d1-airbyte-b1).

## Streams Included

- `account` (`GET /api/v1/account`): Connection check and account balance metadata.
- `catalog` (`GET /api/v1/social/catalog`): Live list of 126+ supported platforms and actions.
- `platform_data` (`POST /api/v1/social/{platform}/{action}`): Structured platform records (e.g., `xiaohongshu/search`, `tiktok/search`, `amazon/search`, `reddit/painpoint`).
- `web_search` (`POST /api/v1/search`): Structured results across 17 search tools (`web`, `news`, `scholar`, `forum`, `shopping`, `places`).

## Quick Import into Airbyte Connector Builder

1. Open **Builder** in Airbyte Cloud or Airbyte OSS.
2. Click **Import a YAML manifest** and upload `manifest.yaml` from this directory.
3. Enter your EveryInfra Bearer API key (`ei_live_...`), choose a platform/action (e.g., `xiaohongshu` / `search`), and click **Test** -> **Publish**.
