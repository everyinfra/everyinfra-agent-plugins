---
name: everyinfra-dlt-pipelines
description: "Use when building dlt (data load tool) Python ingestion pipelines for public e-commerce, social, or local-commerce APIs (Wildberries, Coupang, TikTok Shop, Xiaohongshu, Amazon, Keeta HK+GCC, or any of 176 EveryInfra platforms / 1,820 APIs) into DuckDB, Postgres, BigQuery, or Snowflake."
---

# EveryInfra dlt Pipeline Skill

1. **Install dependencies**:
   ```bash
   uv add dlt duckdb httpx
   ```
2. **Configure credentials** in `.dlt/secrets.toml` (never commit secrets):
   ```toml
   [sources.everyinfra]
   api_key = "your_api_key_here"
   ```
   Or set `export EVERYINFRA_API_KEY=...` (onboarding guide: `https://everyinfra.com/auth.md`).
3. **Inspect live catalog without a key**:
   ```bash
   curl -s "https://api.everyinfra.com/api/v1/social/catalog?compact=1"
   ```
4. **Import a verified source factory** from `everyinfra_dlt_sources.py`:
   - `wildberries_source(product_ids=["219572928"], seller_ids=["139652"])`
   - `coupang_source(product_ids=["7335597976"], keywords=["무선 이어폰"])`
   - `tiktok_shop_source(keywords=["serum"], country="US", include_hot_products=True)`
   - `xiaohongshu_source(keywords=["防晒霜"], product_keywords=["咖啡机"])`
   - `amazon_source(keywords=["mechanical keyboard"], domain="amazon.com")`
   - `keeta_source(region="hk", language="en", max_pages=2)` (strictly `hk`, `sa`, `ae`, `qa`, `kw`, `bh` only)
   - `everyinfra_social_source(platform="tripadvisor", action="reviews", params={"url": "..."})`
5. **Load to any dlt destination** (`duckdb`, `postgres`, `bigquery`, `snowflake`, `filesystem`):
   ```python
   import dlt
   from everyinfra_dlt_sources import wildberries_source

   pipeline = dlt.pipeline(
       pipeline_name="wildberries_everyinfra",
       destination="duckdb",
       dataset_name="wildberries_public",
   )
   info = pipeline.run(wildberries_source(product_ids=["219572928"], include_reviews=True))
   print(info)
   ```
