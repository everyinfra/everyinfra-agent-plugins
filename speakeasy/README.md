# EveryInfra Curated OpenAPI Spec for Multi-Language SDK Generation

This directory hosts [`everyinfra-sdk-openapi.yaml`](./everyinfra-sdk-openapi.yaml) — a curated, strongly-typed **35-operation OpenAPI 3.0.3** specification derived from [`https://everyinfra.com/openapi.json`](https://everyinfra.com/openapi.json) for idiomatic multi-language SDK generation (**Go, Java, Rust, PHP, Ruby, C#, TypeScript, Python**) via Speakeasy.

Why curated (35 operations) instead of raw 1,209 expanded paths?
- Exposes the universal `POST /api/v1/social` gateway (all **139 platforms / 1,151 APIs**) plus `POST /api/v1/search` (**17 live search & Markdown read/map/crawl tools**) and strongly-typed helpers for top verticals (`twitter`, 9-platform video transcripts, `xiaohongshu`, `pinduoduo`, `amazon`, `google_maps_reviews`).
- Excludes internal console endpoints (`/portal/api/*`) and held endpoints so generated SDKs stay lean, fast-compiling, and strictly Bearer-authenticated.
- Built-in `x-speakeasy-retries` exponential backoff on `429 / 502 / 503 / 504` and optional `Idempotency-Key` headers.

- Console / API Key: [everyinfra.com/app](https://everyinfra.com/app?utm_source=sdk&utm_medium=openapi&utm_campaign=d1-speakeasy&arm=b1)
- Documentation: [everyinfra.com/en/docs](https://everyinfra.com/en/docs?utm_source=sdk&utm_medium=openapi&utm_campaign=d1-speakeasy&arm=b1)
