# Top-16 Production Error-Fix & Migration Recipes (`Python` + `Node.js`)

Single-file, zero-dependency emergency drop-in scripts for the 16 most common scraping blocks, parser breaking changes, and outage fallbacks (`461`, `429`, `54001`, `402`, `410`, Amazon JP/ES/IT & Capterra breaking changes, Weibo/Zhihu degradation, WeChat OA discontinued exporters, Reddit archive/OAuth outages). Every script supports `--dry-run` (offline inspection) and live execution with an EveryInfra API key (pure USD pay-as-you-go from `$0.56 / 1,000` calls; **failed synchronous calls are not charged**).

> **Instant `$10` Key (No Signup)**: [中文免注册预付直达](https://everyinfra.com/prepaid?ref=d1-clone-prepaid-b1) · [English Prepaid](https://everyinfra.com/en/prepaid?ref=d1-clone-prepaid-b1)

| # | Blocking Error / Scenario | Python (stdlib) | Node.js (ESM) | Transparent Pricing / Instant Key |
|---|---|---|---|---|
| 01 | 小红书 `461` / `xsec_token` 失效 | [`01_xiaohongshu_461_xsec_token_fix.py`](01_xiaohongshu_461_xsec_token_fix.py) | [`01_xiaohongshu_461_xsec_token_fix.mjs`](01_xiaohongshu_461_xsec_token_fix.mjs) | [`/xiaohongshu-api/pricing`](https://everyinfra.com/xiaohongshu-api/pricing?ref=d4-fix-xhs-461-b1) |
| 02 | 抖音无 Cookie `429` 限流 | [`02_douyin_nocookie_429_fix.py`](02_douyin_nocookie_429_fix.py) | [`02_douyin_nocookie_429_fix.mjs`](02_douyin_nocookie_429_fix.mjs) | [`/douyin-api/pricing`](https://everyinfra.com/douyin-api/pricing?ref=d4-fix-douyin-429-b1) |
| 03 | YouTube `yt-dlp` Bot `429` 拦截 | [`03_youtube_ytdlp_bot_429_fix.py`](03_youtube_ytdlp_bot_429_fix.py) | [`03_youtube_ytdlp_bot_429_fix.mjs`](03_youtube_ytdlp_bot_429_fix.mjs) | [`/en/prepaid`](https://everyinfra.com/en/prepaid?ref=d4-fix-yt-429-b1) |
| 04 | HTTP `402` 额度耗尽平滑接管 | [`04_http_402_quota_exhausted_fix.py`](04_http_402_quota_exhausted_fix.py) | [`04_http_402_quota_exhausted_fix.mjs`](04_http_402_quota_exhausted_fix.mjs) | [`/en/prepaid`](https://everyinfra.com/en/prepaid?ref=d4-fix-402-quota-b1) |
| 05 | TikTok `429` 限速采集替换 | [`05_tiktok_429_rate_limit_fix.py`](05_tiktok_429_rate_limit_fix.py) | [`05_tiktok_429_rate_limit_fix.mjs`](05_tiktok_429_rate_limit_fix.mjs) | [`/en/prepaid`](https://everyinfra.com/en/prepaid?ref=d4-fix-tiktok-429-b1) |
| 06 | 淘宝 / 1688 反爬拦截替换 | [`06_taobao_1688_antibot_fix.py`](06_taobao_1688_antibot_fix.py) | [`06_taobao_1688_antibot_fix.mjs`](06_taobao_1688_antibot_fix.mjs) | [`/taobao-api/pricing`](https://everyinfra.com/taobao-api/pricing?ref=d4-fix-taobao-1688-b1) · [`/alibaba1688-api/pricing`](https://everyinfra.com/alibaba1688-api/pricing?ref=d4-fix-taobao-1688-b1) |
| 07 | 拼多多 `54001` 风控拦截替换 | [`07_pinduoduo_54001_antibot_fix.py`](07_pinduoduo_54001_antibot_fix.py) | [`07_pinduoduo_54001_antibot_fix.mjs`](07_pinduoduo_54001_antibot_fix.mjs) | [`/pinduoduo-api`](https://everyinfra.com/pinduoduo-api?ref=d4-fix-pdd-54001-b1) |
| 08 | Reddit `429` / OAuth 停服替换 | [`08_reddit_429_oauth_shutdown_fix.py`](08_reddit_429_oauth_shutdown_fix.py) | [`08_reddit_429_oauth_shutdown_fix.mjs`](08_reddit_429_oauth_shutdown_fix.mjs) | [`/en/prepaid`](https://everyinfra.com/en/prepaid?ref=d4-fix-reddit-429-b1) |
| 09 | Google CSE `410` 停服平替 | [`09_google_cse_410_sunset_fix.py`](09_google_cse_410_sunset_fix.py) | [`09_google_cse_410_sunset_fix.mjs`](09_google_cse_410_sunset_fix.mjs) | [`/en/prepaid`](https://everyinfra.com/en/prepaid?ref=d4-fix-serp-cse-b1) |
| 10 | 网页正文/Markdown `429` 提取 | [`10_web_markdown_429_extract_fix.py`](10_web_markdown_429_extract_fix.py) | [`10_web_markdown_429_extract_fix.mjs`](10_web_markdown_429_extract_fix.mjs) | [`/en/prepaid`](https://everyinfra.com/en/prepaid?ref=d4-fix-web-429-b1) |
| 11 | SERP / AI Overview / Maps 涨门槛平替（16 项 AI 搜索 `$0.694/1K`、`crosscheck $2.778/1K`，`$10` 起充无 `$5,000` 锁存） | [`apiserpent_switch.py`](apiserpent_switch.py) | [`apiserpent_switch.mjs`](apiserpent_switch.mjs) | [`/en/search/web`](https://everyinfra.com/en/search/web?ref=d4-dh-apiserpent-b1) · [`/en/prepaid`](https://everyinfra.com/en/prepaid?ref=d4-dh-apiserpent-b1) |
| 12 | Instagram / TikTok / Shopee 故障应急切流（IG/TikTok `$0.556/1K`，无单次底费）+ 小红书/抖音纯 USD 平价直连（XHS `$5.556/1K` / 抖音视频 `$0.556/1K`） | [`ig_tiktok_shopee_switch.py`](ig_tiktok_shopee_switch.py) · [`xhs_douyin_flat_usd.py`](xhs_douyin_flat_usd.py) | — | [`/en/instagram-api/pricing`](https://everyinfra.com/en/instagram-api/pricing?ref=d4-dh-ig-tiktok-b1) · [`/xiaohongshu-api/pricing`](https://everyinfra.com/xiaohongshu-api/pricing?ref=d4-dh-okdata-xhs-b1) |
| 13 | Amazon 多区 (`co.jp` / `es` / `it`) & Capterra 改版解析失效急救（Amazon 搜索 `$2.24/1K`、评论/详情/榜单与 Capterra 评论/分类 `$1.39/1K`） | [`amazon_capterra_breaking_fix.py`](amazon_capterra_breaking_fix.py) | [`amazon_capterra_breaking_fix.mjs`](amazon_capterra_breaking_fix.mjs) | [`/en/amazon-api`](https://everyinfra.com/en/amazon-api?ref=d1-rad-amzcap-b1) · [`/en/capterra-api`](https://everyinfra.com/en/capterra-api?ref=d1-rad-amzcap-b1) · [`/en/prepaid`](https://everyinfra.com/en/prepaid?ref=d1-rad-amzcap-b1) |
| 14 | 微博 (`65` 项) & 知乎 (`33` 项) 反爬降级/高延迟无 Cookie 直连（热榜/评论/主页 `$0.56/1K`、搜索 `$0.79–$0.81/1K`） | [`weibo_zhihu_degraded_fix.py`](weibo_zhihu_degraded_fix.py) | [`weibo_zhihu_degraded_fix.mjs`](weibo_zhihu_degraded_fix.mjs) | [`/weibo-api/pricing`](https://everyinfra.com/weibo-api/pricing?ref=d1-rad-wbzh-b1) · [`/zhihu-api/pricing`](https://everyinfra.com/zhihu-api/pricing?ref=d1-rad-wbzh-b1) · [`/prepaid`](https://everyinfra.com/prepaid?ref=d1-rad-wbzh-b1) |
| 15 | 微信公众号导出器停更外溢（`wechat-article-exporter` `2026-07-30` 停维 / `2026-11-09` 旧站 `404` + 衍生工具漏抓与微信读书限窗；文章详情/阅读量 `$5.56/1K`、搜文章 `$8.00/1K`） | [`wechat_oa_exporter_switch.py`](wechat_oa_exporter_switch.py) | — | [`/wechat-oa-api/pricing`](https://everyinfra.com/wechat-oa-api/pricing?ref=d4-wx-exporter-b1) · [`/mcp-server/wechat-oa`](https://everyinfra.com/mcp-server/wechat-oa?ref=d4-wx-exporter-b1) |
| 16 | Reddit 镜像集体宕机与 OAuth/PRAW 断服迁移（`Arctic Shift 500` / `PullPush` 超时；26 项同步端点 `$0.56–$0.79/1K`，免 OAuth 排队） | [`reddit_arctic_pullpush_switch.py`](reddit_arctic_pullpush_switch.py) | — | [`/en/reddit-api/pricing`](https://everyinfra.com/en/reddit-api/pricing?ref=d4-rd-outage-b1) · [`/en/prepaid`](https://everyinfra.com/en/prepaid?ref=d4-rd-outage-b1) |

## Quick Usage

```bash
# Offline dry-run (no API key needed)
python3 examples/error-fix-recipes/01_xiaohongshu_461_xsec_token_fix.py --dry-run
node examples/error-fix-recipes/01_xiaohongshu_461_xsec_token_fix.mjs --dry-run

# Live run with your key
export EVERYINFRA_API_KEY="ei_..."
python3 examples/error-fix-recipes/01_xiaohongshu_461_xsec_token_fix.py
```
