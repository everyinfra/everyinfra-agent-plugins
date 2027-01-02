# Top-10 Production Error-Fix & Migration Recipes (`Python` + `Node.js`)

Single-file, zero-dependency emergency drop-in scripts for the 10 most common scraping blocks (`461`, `429`, `54001`, `402`, `410`). Every script supports `--dry-run` (offline inspection) and live execution with an EveryInfra API key (pure USD pay-as-you-go from `$0.56 / 1,000` calls; **failed synchronous calls are not charged**).

> **Instant `$10` Key (No Signup)**: [中文免注册预付直达](https://everyinfra.com/prepaid?ref=d1-clone-prepaid-b1) · [English Prepaid](https://everyinfra.com/en/prepaid?ref=d1-clone-prepaid-b1)

| # | Blocking Error / Scenario | Python (stdlib) | Node.js (ESM) | Transparent Pricing / Instant Key |
|---|---|---|---|---|
| 01 | 小红书 `461` / `xsec_token` 失效 | [`01_xiaohongshu_461_xsec_token_fix.py`](01_xiaohongshu_461_xsec_token_fix.py) | [`01_xiaohongshu_461_xsec_token_fix.mjs`](01_xiaohongshu_461_xsec_token_fix.mjs) | [`/xiaohongshu-api/pricing`](https://everyinfra.com/xiaohongshu-api/pricing?ref=d4-fix-xhs-461-b1) |
| 02 | 抖音无 Cookie `429` 限流 | [`02_douyin_nocookie_429_fix.py`](02_douyin_nocookie_429_fix.py) | [`02_douyin_nocookie_429_fix.mjs`](02_douyin_nocookie_429_fix.mjs) | [`/douyin-api/pricing`](https://everyinfra.com/douyin-api/pricing?ref=d4-fix-douyin-429-b1) |
| 03 | YouTube `yt-dlp` Bot `429` 拦截 | [`03_youtube_ytdlp_bot_429_fix.py`](03_youtube_ytdlp_bot_429_fix.py) | [`03_youtube_ytdlp_bot_429_fix.mjs`](03_youtube_ytdlp_bot_429_fix.mjs) | [`/en/prepaid`](https://everyinfra.com/en/prepaid?ref=d4-fix-yt-429-b1) |
| 04 | HTTP `402` 额度耗尽平滑接管 | [`04_http_402_quota_exhausted_fix.py`](04_http_402_quota_exhausted_fix.py) | [`04_http_402_quota_exhausted_fix.mjs`](04_http_402_quota_exhausted_fix.mjs) | [`/en/prepaid`](https://everyinfra.com/en/prepaid?ref=d4-fix-402-quota-b1) |
| 05 | TikTok `429` 限速采集替换 | [`05_tiktok_429_rate_limit_fix.py`](05_tiktok_429_rate_limit_fix.py) | [`05_tiktok_429_rate_limit_fix.mjs`](05_tiktok_429_rate_limit_fix.mjs) | [`/en/prepaid`](https://everyinfra.com/en/prepaid?ref=d4-fix-tiktok-429-b1) |
| 06 | 淘宝 / 1688 反爬拦截替换 | [`06_taobao_1688_antibot_fix.py`](06_taobao_1688_antibot_fix.py) | [`06_taobao_1688_antibot_fix.mjs`](06_taobao_1688_antibot_fix.mjs) | [`/taobao-api`](https://everyinfra.com/taobao-api?ref=d4-fix-taobao-1688-b1) |
| 07 | 拼多多 `54001` 风控拦截替换 | [`07_pinduoduo_54001_antibot_fix.py`](07_pinduoduo_54001_antibot_fix.py) | [`07_pinduoduo_54001_antibot_fix.mjs`](07_pinduoduo_54001_antibot_fix.mjs) | [`/pinduoduo-api`](https://everyinfra.com/pinduoduo-api?ref=d4-fix-pdd-54001-b1) |
| 08 | Reddit `429` / OAuth 停服替换 | [`08_reddit_429_oauth_shutdown_fix.py`](08_reddit_429_oauth_shutdown_fix.py) | [`08_reddit_429_oauth_shutdown_fix.mjs`](08_reddit_429_oauth_shutdown_fix.mjs) | [`/en/prepaid`](https://everyinfra.com/en/prepaid?ref=d4-fix-reddit-429-b1) |
| 09 | Google CSE `410` 停服平替 | [`09_google_cse_410_sunset_fix.py`](09_google_cse_410_sunset_fix.py) | [`09_google_cse_410_sunset_fix.mjs`](09_google_cse_410_sunset_fix.mjs) | [`/en/prepaid`](https://everyinfra.com/en/prepaid?ref=d4-fix-serp-cse-b1) |
| 10 | 网页正文/Markdown `429` 提取 | [`10_web_markdown_429_extract_fix.py`](10_web_markdown_429_extract_fix.py) | [`10_web_markdown_429_extract_fix.mjs`](10_web_markdown_429_extract_fix.mjs) | [`/en/prepaid`](https://everyinfra.com/en/prepaid?ref=d4-fix-web-429-b1) |

## Quick Usage

```bash
# Offline dry-run (no API key needed)
python3 examples/error-fix-recipes/01_xiaohongshu_461_xsec_token_fix.py --dry-run
node examples/error-fix-recipes/01_xiaohongshu_461_xsec_token_fix.mjs --dry-run

# Live run with your key
export EVERYINFRA_API_KEY="ei_..."
python3 examples/error-fix-recipes/01_xiaohongshu_461_xsec_token_fix.py
```
