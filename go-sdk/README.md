# EveryInfra Go SDK (`go-sdk`)

[![Official Chrome Extension](https://img.shields.io/badge/Chrome_Extension-Page_Data_to_JSON_%26_MCP-4285F4?style=flat-square&logo=googlechrome&logoColor=white)](https://chromewebstore.google.com/detail/gnmkblkcbedikacekhcbjklafgdifknk)

Zero-dependency official Go client (`net/http` stdlib only) for [EveryInfra](https://everyinfra.com/en/docs?ref=d1-go-sdk-b1):

- **138 structured public-data platforms (1,595 APIs)**: TikTok, TikTok Shop, YouTube, Xiaohongshu (RedNote), Douyin, Instagram, Amazon, Shopee, Pinduoduo, 1688, X (Twitter), Reddit, LinkedIn, Google Maps, and ChatGPT/Perplexity citations.
- **17 live web search & Markdown crawl tools (`$0.69/1K`)**: `web`, `deep`, `news`, `forum`, `scholar`, `shopping`, `places`, `semantic`, `crosscheck`, plus Firecrawl v1 HTTP 410 drop-in `read`, `map`, and `crawl`.
- **9 platform-native video transcript endpoints**: `youtube/transcript`, `tiktok/transcript`, `douyin/transcript`, `bilibili/subtitles`, `twitter/video_transcript`, `reddit/post_transcript`, `facebook/post_transcript`, `linkedin/transcript`, `youku/transcript` (`$0.56/1K` native captions; `$2.50/1K min` long-video ASR).
- **Production defaults**: automatic `Idempotency-Key`, exponential backoff on `429/502/503/504`, and automatic async `job_id` polling. Pay-as-you-go USD from `$0.56/1K` with per-key spend caps and RPM limits.

## Installation

```bash
go get github.com/everyinfra/everyinfra-agent-plugins/go-sdk@latest
```

Set your API key (create one at [everyinfra.com/app](https://everyinfra.com/app?ref=d1-go-sdk-b1)):

```bash
export EVERYINFRA_API_KEY="ei_..."
```

## Quick Start

```go
package main

import (
	"context"
	"fmt"
	"log"

	everyinfra "github.com/everyinfra/everyinfra-agent-plugins/go-sdk"
)

func main() {
	client, err := everyinfra.NewClient("") // reads EVERYINFRA_API_KEY
	if err != nil {
		log.Fatal(err)
	}

	ctx := context.Background()

	// 1. Live web search
	searchRes, err := client.Search(ctx, "web", "EveryInfra API pricing", map[string]any{"num": 5})
	if err != nil {
		log.Fatal(err)
	}
	fmt.Println("Search:", searchRes)

	// 2. Clean webpage Markdown (Firecrawl v1 410 drop-in replacement)
	pageRes, err := client.ReadWebpage(ctx, "https://everyinfra.com/en/docs", "read", 0, "")
	if err != nil {
		log.Fatal(err)
	}
	fmt.Println("Page:", pageRes)

	// 3. Structured platform data (156 platforms / 1,595 APIs)
	dataRes, err := client.CallData(ctx, "xiaohongshu", "search", map[string]any{"keyword": "camping", "limit": 10}, "")
	if err != nil {
		log.Fatal(err)
	}
	fmt.Println("Xiaohongshu:", dataRes)

	// 4. Platform-native video transcript (9 platforms)
	trRes, err := client.ExtractVideoTranscript(ctx, "youtube", "https://www.youtube.com/watch?v=k8MffCphXJY")
	if err != nil {
		log.Fatal(err)
	}
	fmt.Println("Transcript:", trRes)
}
```

## Links

- **Get an API Key**: [everyinfra.com/app](https://everyinfra.com/app?ref=d1-go-sdk-b1)
- **Full API Documentation (156 Platforms / 1,595 APIs)**: [everyinfra.com/en/docs](https://everyinfra.com/en/docs?ref=d1-go-sdk-b1)
- **Transparent USD Pricing**: [everyinfra.com/en/pricing](https://everyinfra.com/en/pricing?ref=d1-go-sdk-b1)
- **Remote MCP Server**: [everyinfra.com/en/mcp-server](https://everyinfra.com/en/mcp-server?ref=d1-go-sdk-b1)
