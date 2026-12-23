# EveryInfra Swift SDK (`0.1.0`)

Zero-dependency Swift (`async/await` + `Foundation` `URLSession`) SDK for [EveryInfra](https://everyinfra.com/en/docs?ref=d1-swift-sdk-b1) — iOS 16+, macOS 13+, and server-side Swift. One Bearer API key for **156 platforms (1,595 structured public data APIs)**, **17 live web search & Markdown crawl tools** (`$0.69/1K`), **31 live X/Twitter endpoints** (`$0.56–$0.79/1K`, TwitterAPI.io HTTP 410 drop-in), and **9 per-platform video transcript endpoints** (`$0.56/1K` native captions; `$2.50/1K min` long-video ASR).

Billed pay-as-you-go in USD from `$0.56/1K` calls with per-key USD spend caps and RPM limits.

## Quickstart

```swift
import EveryInfra

let client = EveryInfraClient(apiKey: ProcessInfo.processInfo.environment["EVERYINFRA_API_KEY"])
let results = try await client.search(tool: "web", params: ["q": "Swift AI agents", "num": 5])
let tweets = try await client.searchX(keyword: "SwiftUI")
let captions = try await client.videoTranscript(platform: "youtube", url: "https://youtu.be/k8MffCphXJY")
```

## Run Tests

```bash
swift test
```

## Links

- API Docs: https://everyinfra.com/en/docs?ref=d1-swift-sdk-b1
- Console & API Keys: https://everyinfra.com/app?ref=d1-swift-sdk-b1
- Pricing: https://everyinfra.com/en/pricing?ref=d1-swift-sdk-b1
