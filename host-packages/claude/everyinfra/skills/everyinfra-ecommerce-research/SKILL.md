---
name: everyinfra-ecommerce-research
description: Run cross-border product sourcing, catalog benchmarking, and buyer review mining across Amazon, TikTok Shop, 1688, Shopee, Pinduoduo, and Xiaohongshu via EveryInfra structured data APIs. Use when researching winning SKUs, supplier listings, or customer feedback.
---

# EveryInfra cross-border e-commerce research

Use `everyinfra_list_capabilities` and `everyinfra_call` to pull structured product, shop, and buyer-review records without managing browser cookies.

1. Confirm target platforms first via `everyinfra_list_capabilities` (for example `amazon`, `tiktok_shop`, `1688`, `shopee`, `pinduoduo`, or `xiaohongshu` `product_search` / `product_detail` / `reviews`).
2. Start with a bounded search query (`limit` 10–25) to inspect live field names and response shapes before scaling to detail or review endpoints.
3. For Xiaohongshu commerce research, combine `xiaohongshu/product_search`, `xiaohongshu/product_detail`, and `xiaohongshu/reviews` with `xiaohongshu/search` to cross-check organic seeding volume against review feedback.
4. For Pinduoduo (拼多多) sourcing and subsidy tracking, combine the 15 sync endpoints (`pinduoduo/search`, `pinduoduo/product_detail`, `pinduoduo/reviews`, `pinduoduo/subsidy_check`, `pinduoduo/subsidy_products`, `pinduoduo/shop_info`, `pinduoduo/flash_sales`, `pinduoduo/live_ranking`, `pinduoduo/trending_searches`).
5. Normalize currencies, deduplicate by SKU or product URL, and separate verified listing fields from inferred recommendations.
6. Pass an `Idempotency-Key` on async jobs and preserve original item URLs and timestamps for auditability.
