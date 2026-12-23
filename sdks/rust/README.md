# `everyinfra` — Official Rust SDK

Async Rust client (`reqwest` + `serde` + `tokio`) for **EveryInfra** — **156 platforms / 1,595 structured data APIs**, **17 live search tools**, **TwitterAPI.io HTTP 410 drop-in**, **Firecrawl v1 410 Markdown reader**, and **9-platform vertical video transcripts** (`$0.56/1K` native captions; `$2.50/1K min` long-video ASR).

- Pay-as-you-go USD from **$0.56 / 1K calls** (failed synchronous calls are not charged; per-key USD spend caps & RPM limits).
- Automatic `Idempotency-Key`, 429/502/503/504 exponential backoff, and async `job_id` polling.
- Get API Key: [everyinfra.com/app](https://everyinfra.com/app?utm_source=crates&utm_medium=sdk&utm_campaign=d1-rust-sdk&arm=b1) · Docs: [everyinfra.com/en/docs](https://everyinfra.com/en/docs?utm_source=crates&utm_medium=sdk&utm_campaign=d1-rust-sdk&arm=b1)

## Quick Start

```rust
use everyinfra::EveryInfraClient;

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    let client = EveryInfraClient::from_env()?;
    let tweets = client.x_search("rust async").await?;
    let transcript = client.video_transcript("youtube", "https://www.youtube.com/watch?v=dQw4w9WgXcQ").await?;
    println!("{tweets}\n{transcript}");
    Ok(())
}
```
