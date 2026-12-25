# EveryInfra Supported Platforms & Transparent USD Pricing (176 Platforms / 1,785 APIs)

> Live snapshot verified on `2026-12-26` against `GET https://api.everyinfra.com/api/v1/social/catalog?compact=1` (**176 platforms**, **1,785 structured REST APIs across 11 categories**: Data APIs `156` platforms / `1,716` endpoints + `SEO / GEO` `20` platforms / `69` endpoints) plus **17 standalone AI search tools** (`GET https://api.everyinfra.com/api/v1/search/tools`). Pay-as-you-go in USD from `$0.56 / 1K` calls; **failed synchronous calls are not charged**.

- **API Keys & Console**: [everyinfra.com/app](https://everyinfra.com/app?ref=d1-platforms-doc-b1)
- **Full API Docs**: [everyinfra.com/en/docs](https://everyinfra.com/en/docs?ref=d1-platforms-doc-b1)
- **MCP Server Setup**: [everyinfra.com/en/mcp-server](https://everyinfra.com/en/mcp-server?ref=d1-platforms-doc-b1)
- **Live Compact Catalog JSON**: `GET https://api.everyinfra.com/api/v1/social/catalog?compact=1`

## Category Summary (11 Categories · 176 Platforms · 1,785 Structured APIs)

| Category | Platforms | Endpoints | From (USD / 1K) | Sample Platform Slugs |
|---|---:|---:|---:|---|
| **Social Media** (`social`) | 49 | 654 | `$0.56` | `baidu_hot`, `behance`, `bluesky`, `deviantart`, `discord`, `discourse`, `douban`, `douyin` ... |
| **E-Commerce** (`ecommerce`) | 29 | 293 | `$0.56` | `alibaba1688`, `alibaba_intl`, `aliexpress`, `amazon`, `app_store`, `coupang`, `craigslist`, `dewu` ... |
| **Video & Transcripts** (`video`) | 16 | 254 | `$0.56` | `bilibili`, `dailymotion`, `douyu`, `fanqie`, `hongguo`, `huya`, `iqiyi`, `maoyan` ... |
| **Knowledge & Q&A** (`knowledge`) | 17 | 168 | `$0.56` | `academic_data`, `ai_models`, `arxiv`, `bangumi`, `crexi`, `eventbrite`, `github`, `grokipedia` ... |
| **Business & Reviews** (`business`) | 9 | 114 | `$0.56` | `cn_tender`, `company_data`, `company_registry`, `economic_data`, `fda`, `gov_contracts`, `product_recalls`, `us_regulations` ... |
| **Finance & Crypto** (`finance`) | 6 | 92 | `$0.56` | `crypto_market`, `crypto_news`, `guba`, `kalshi`, `polymarket`, `yahoo_finance` |
| **SEO / GEO** (`ai_seo`) | 20 | 69 | `$0.56` | `ai_answers`, `backlinks`, `bing`, `chatgpt`, `copilot`, `duckduckgo`, `gemini`, `google_ads_transparency` ... |
| **Jobs & Recruiting** (`jobs`) | 9 | 49 | `$0.56` | `ats_jobs`, `dice`, `glassdoor`, `indeed`, `naukri`, `seek`, `stepstone`, `upwork` ... |
| **Maps & Local** (`maps`) | 9 | 37 | `$0.56` | `apple_maps`, `baidu_maps`, `bing_maps`, `dianping`, `duckduckgo_maps`, `google_maps_reviews`, `keeta`, `meituan` ... |
| **Lead Gen & Company** (`lead_gen`) | 7 | 34 | `$0.56` | `capterra`, `clutch`, `g2`, `linkedin`, `owler`, `thomasnet`, `trustpilot` |
| **Travel & Hospitality** (`travel`) | 5 | 21 | `$0.56` | `agoda`, `airbnb`, `booking`, `expedia`, `tripadvisor` |
| **Total (Structured APIs)** | **176** | **1,785** | **`$0.56`** | Plus **17 standalone AI search / read / map / crawl tools** (`$0.69/1K`) |

## Complete 176-Platform Directory by Category

### Social Media (`social` — 49 platforms, 654 endpoints)

`baidu_hot`, `behance`, `bluesky`, `deviantart`, `discord`, `discourse`, `douban`, `douyin`, `dribbble`, `facebook`, `flickr`, `gab`, `hackernews`, `hupu`, `instagram`, `juejin`, `kuaishou`, `lemmy`, `lobsters`, `lowendtalk`, `mastodon`, `medium`, `nextdoor`, `nodeseek`, `patreon`, `pinterest`, `producthunt`, `ptt`, `quora`, `reddit`, `snapchat`, `sspai`, `stackoverflow`, `substack`, `telegram`, `threads`, `tieba`, `tiktok`, `toutiao`, `truth_social`, `tumblr`, `twitter`, `v2ex`, `vk`, `wechat_channels`, `wechat_oa`, `weibo`, `xiaohongshu`, `zhihu`

### E-Commerce (`ecommerce` — 29 platforms, 293 endpoints)

`alibaba1688`, `alibaba_intl`, `aliexpress`, `amazon`, `app_store`, `coupang`, `craigslist`, `dewu`, `dongchedi`, `ebay`, `etsy`, `google_play`, `jd`, `kleinanzeigen`, `olx`, `pinduoduo`, `shopee`, `shopify`, `steam`, `taobao`, `taptap`, `temu`, `tokopedia`, `trendyol`, `walmart`, `weidian`, `wildberries`, `xianyu`, `zhuanzhuan`

### Video & Transcripts (`video` — 16 platforms, 254 endpoints)

`bilibili`, `dailymotion`, `douyu`, `fanqie`, `hongguo`, `huya`, `iqiyi`, `maoyan`, `netease_music`, `odysee`, `rumble`, `soundcloud`, `spotify`, `twitch`, `youku`, `youtube`

### Knowledge & Q&A (`knowledge` — 17 platforms, 168 endpoints)

`academic_data`, `ai_models`, `arxiv`, `bangumi`, `crexi`, `eventbrite`, `github`, `grokipedia`, `huggingface`, `mcp_registry`, `natural_hazards`, `package_registry`, `realtor`, `vulnerabilities`, `web_reader`, `wikipedia`, `zillow`

### Business & Reviews (`business` — 9 platforms, 114 endpoints)

`cn_tender`, `company_data`, `company_registry`, `economic_data`, `fda`, `gov_contracts`, `product_recalls`, `us_regulations`, `vehicle_data`

### Finance & Crypto (`finance` — 6 platforms, 92 endpoints)

`crypto_market`, `crypto_news`, `guba`, `kalshi`, `polymarket`, `yahoo_finance`

### SEO / GEO (`ai_seo` — 20 platforms, 69 endpoints)

`ai_answers`, `backlinks`, `bing`, `chatgpt`, `copilot`, `duckduckgo`, `gemini`, `google_ads_transparency`, `google_ai_mode`, `google_ai_overview`, `google_news`, `google_shopping`, `google_trends`, `keywords`, `naver`, `perplexity`, `seo_domains`, `similarweb`, `web`, `yandex`

### Jobs & Recruiting (`jobs` — 9 platforms, 49 endpoints)

`ats_jobs`, `dice`, `glassdoor`, `indeed`, `naukri`, `seek`, `stepstone`, `upwork`, `xing`

### Maps & Local (`maps` — 9 platforms, 37 endpoints)

`apple_maps`, `baidu_maps`, `bing_maps`, `dianping`, `duckduckgo_maps`, `google_maps_reviews`, `keeta`, `meituan`, `yelp`

### Lead Gen & Company (`lead_gen` — 7 platforms, 34 endpoints)

`capterra`, `clutch`, `g2`, `linkedin`, `owler`, `thomasnet`, `trustpilot`

### Travel & Hospitality (`travel` — 5 platforms, 21 endpoints)

`agoda`, `airbnb`, `booking`, `expedia`, `tripadvisor`
