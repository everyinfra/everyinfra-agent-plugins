---
name: everyinfra-ecommerce-research
description: Run cross-border product sourcing, catalog benchmarking, and buyer review mining across Amazon, TikTok Shop, 1688, Shopee, and Xiaohongshu via EveryInfra structured data APIs. Use when researching winning SKUs, supplier listings, or customer feedback.
---

# EveryInfra cross-border e-commerce research

Use `everyinfra_list_capabilities` and `everyinfra_call` to pull structured product, shop, and buyer-review records without managing browser cookies.

1. Confirm target platforms first via `everyinfra_list_capabilities` (for example `amazon`, `tiktok_shop`, `1688`, `shopee`, or `xiaohongshu` `product_search` / `product_detail` / `reviews`).
2. Start with a bounded search query (`limit` 10–25) to inspect live field names and response shapes before scaling to detail or review endpoints.
3. For Xiaohongshu commerce research, combine `xiaohongshu/product_search`, `xiaohongshu/product_detail`, and `xiaohongshu/reviews` with `xiaohongshu/search` to cross-check organic seeding volume against review feedback.
4. Normalize currencies, deduplicate by SKU or product URL, and separate verified listing fields from inferred recommendations.
5. Pass an `Idempotency-Key` on async jobs and preserve original item URLs and timestamps for auditability.
