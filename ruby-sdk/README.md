# EveryInfra Ruby SDK (`ruby-sdk`)

[![Official Chrome Extension](https://img.shields.io/badge/Chrome_Extension-Page_Data_to_JSON_%26_MCP-4285F4?style=flat-square&logo=googlechrome&logoColor=white)](https://chromewebstore.google.com/detail/gnmkblkcbedikacekhcbjklafgdifknk)

Zero-dependency official Ruby client (`net/http` + `json` stdlib only) for [EveryInfra](https://everyinfra.com/en/docs?ref=d1-ruby-sdk-b1):

- **138 structured public-data platforms (1,595 APIs)**: TikTok, TikTok Shop, YouTube, Xiaohongshu (RedNote), Douyin, Instagram, Amazon, Shopee, Pinduoduo, 1688, X (Twitter), Reddit, LinkedIn, Google Maps, and ChatGPT/Perplexity citations.
- **17 live web search & Markdown crawl tools (`$0.69/1K`)**: `web`, `deep`, `news`, `forum`, `scholar`, `shopping`, `places`, `semantic`, `crosscheck`, plus Firecrawl v1 HTTP 410 drop-in `read`, `map`, and `crawl`.
- **9 platform-native video transcript endpoints**: `youtube/transcript`, `tiktok/transcript`, `douyin/transcript`, `bilibili/subtitles`, `twitter/video_transcript`, `reddit/post_transcript`, `facebook/post_transcript`, `linkedin/transcript`, `youku/transcript` (`$0.56/1K` native captions; `$2.50/1K min` long-video ASR).
- **Production defaults**: automatic `Idempotency-Key`, exponential backoff on `429/502/503/504`, and automatic async `job_id` polling. Pay-as-you-go USD from `$0.56/1K` with per-key spend caps and RPM limits.

## Quick Start

```ruby
require_relative "lib/everyinfra"

client = EveryInfra::Client.new # reads EVERYINFRA_API_KEY

# 1. Live web search
puts client.search("EveryInfra API pricing", tool: "web", extra: { num: 5 })

# 2. Clean webpage Markdown (Firecrawl v1 410 drop-in replacement)
puts client.read_webpage(url: "https://everyinfra.com/en/docs", mode: "read")

# 3. Structured platform data (156 platforms / 1,595 APIs)
puts client.call_data(platform: "xiaohongshu", action: "search", params: { keyword: "camping", limit: 10 })

# 4. Platform-native video transcript (9 platforms)
puts client.extract_video_transcript(platform: "youtube", url: "https://www.youtube.com/watch?v=k8MffCphXJY")
```

## Links

- **Get an API Key**: [everyinfra.com/app](https://everyinfra.com/app?ref=d1-ruby-sdk-b1)
- **Full API Documentation (156 Platforms / 1,595 APIs)**: [everyinfra.com/en/docs](https://everyinfra.com/en/docs?ref=d1-ruby-sdk-b1)
- **Transparent USD Pricing**: [everyinfra.com/en/pricing](https://everyinfra.com/en/pricing?ref=d1-ruby-sdk-b1)
- **Remote MCP Server**: [everyinfra.com/en/mcp-server](https://everyinfra.com/en/mcp-server?ref=d1-ruby-sdk-b1)
