# EveryInfra Plugin for Dify

Official [EveryInfra](https://everyinfra.com/en/docs?ref=d1-dify-readme-b1) tool plugin (`v0.1.3`) for Dify workflows, chatflows, and AI agents. Connect one API key to fetch structured public data across **184 platforms (1,914 Data & SEO/GEO APIs)** — including **LinkedIn (18 endpoints)**, **TikTok Shop (9 sync `shop_*` endpoints under `tiktok`)**, **Xiaohongshu / RedNote (23 sync endpoints)**, **Pinduoduo (17 sync endpoints)**, and **Web Page Reader (`web_reader` with `read_url`, `read_urls`, `crawl_site`, `check_robots`, and `screenshot`)** — plus **platform-native video transcripts across 9 video platforms** and **17 live AI search tools**.

- **Source repository**: <https://github.com/everyinfra/everyinfra-agent-plugins/tree/main/dify-plugin>
- **Documentation**: <https://everyinfra.com/en/docs?ref=d1-dify-readme-b1>
- **Pricing (USD)**: Pay-as-you-go USD from `$0.56 / 1K` calls (`$0/month` minimum, per-key spend caps and RPM limits). **Failed synchronous calls are not charged.** See <https://everyinfra.com/en/pricing?ref=d1-dify-price-b1>.

## Setup Instructions

1. Create an EveryInfra account and generate an API key in the console: <https://everyinfra.com/app?ref=d1-dify-key-b1>.
2. Install the **EveryInfra** plugin from the Dify Marketplace.
3. Open **Plugins → EveryInfra → Authorize** and paste your `api_key`. Dify validates the credential against `GET https://api.everyinfra.com/api/v1/social/catalog`.
4. Add any of the **6 tools** below to a Dify Workflow, Chatflow, or Agent node.

## Connection & Credential Requirements

- **Required credential**: EveryInfra Bearer API Key (`api_key`, sent via `Authorization: Bearer <key>`).
- **Network requirement**: Outbound HTTPS (`443`) access from the Dify plugin runner to `https://api.everyinfra.com` (fixed API endpoint; no local proxy, browser, or user-supplied arbitrary host is used).
- **Reliability**: Built-in exponential backoff on `429/502/503/504`, automatic `Idempotency-Key` headers, and automatic polling for asynchronous `job_id` endpoints.

## Included Tools (6)

| Tool | Description |
|---|---|
| `call_platform_data` | Call any of **1,914 structured public data & SEO/GEO endpoints across 184 platforms** (`linkedin` 18 endpoints, `tiktok` 51 endpoints incl. 9 TikTok Shop `shop_*` sync actions, `xiaohongshu` 23 endpoints, `web_reader` 5 endpoints incl. `screenshot`, `pinduoduo` 17 endpoints, `douyin`, `youtube`, `instagram`, `amazon`, `bilibili`, `shopee`, `google_maps_reviews`, `chatgpt`, `perplexity`, etc.). |
| `xiaohongshu_suite` | Dedicated Xiaohongshu (RedNote) suite covering 6 high-demand sync workflows (from 23 sync endpoints) without cookies: note search (`$5.56/1K`), batch comment export (`comments_batch`, `$5.56/1K`), Pugongying creator square (`pgy_content_square`, `$16.00/1K`), user search (`search_users`), product search (`product_search`), and product reviews (`reviews`). See <https://everyinfra.com/en/xiaohongshu-api?ref=d1-xhs-api-1227>. |
| `pinduoduo_suite` | Dedicated Pinduoduo sync suite without cookies: product search (`$5.56/1K`), buyer reviews (`$16.67/1K`), 10B subsidy check (`$6.00/1K`), shop info (`$6.00/1K`), shop products (`$5.56/1K`), and trending searches (`$3.00/1K`). |
| `web_crawler` | Web Markdown reader (`read`), site URL mapper (`map`), multi-page filtered crawler (`crawl`), and live browser webpage screenshot via `web_reader/screenshot` (`screenshot`) — no local headless browser required. |
| `extract_video_transcript` | Platform-native video transcripts across 9 video platforms (`youtube`, `tiktok`, `douyin`, `bilibili`, `twitter`, `reddit`, `facebook`, `linkedin`, `youku`). `$0.56/1K` native captions; `$2.50/1K min` long-video ASR. |
| `run_web_search` | Run any of **17 live AI search & web research tools** (`web`, `deep`, `news`, `forum`, `scholar`, `shopping`, `places`, `semantic`, `read`, `map`, `crawl`, `crosscheck`, etc.). |

## Privacy & Support

- See `PRIVACY.md` bundled in this plugin.
- Contact: `hello@everyinfra.com`
