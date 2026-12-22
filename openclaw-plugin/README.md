# EveryInfra Plugin for OpenClaw (`@everyinfra/openclaw-plugin`)

Official zero-dependency OpenClaw plugin connecting OpenClaw agents to **139 platforms (1,151 structured data APIs)**, **17 live web search & page reader tools**, **X (Twitter) data**, and **9-platform vertical video transcripts** behind one USD API key.

Compatible with **OpenClaw 2026.5.x+** (explicit `contracts.tools` manifest enumeration + `name`/`label` tool registration).

**Get an API Key:** [everyinfra.com/app](https://everyinfra.com/app?utm_source=openclaw&utm_medium=plugin&utm_campaign=d1-openclaw&arm=b1) · **Docs:** [everyinfra.com/en/docs](https://everyinfra.com/en/docs?utm_source=openclaw&utm_medium=plugin&utm_campaign=d1-openclaw&arm=b1) · **Pricing:** [everyinfra.com/en/pricing](https://everyinfra.com/en/pricing?utm_source=openclaw&utm_medium=plugin&utm_campaign=d1-openclaw&arm=b1)

## Registered Tools (`contracts.tools`)

| Tool | Purpose |
|---|---|
| `everyinfra_social_data` | Structured JSON across 139 platforms / 1,151 APIs (`xiaohongshu`, `tiktok`, `amazon`, `linkedin`, `instagram`, `youtube`, `reddit`, etc.) with automatic `Idempotency-Key`, 503 retry, and `202` async job polling |
| `everyinfra_web_search` | 17 live search tools (`web`, `news`, `scholar`, `places`, `shopping`, `forum`, `media`, `answer`) |
| `everyinfra_web_reader` | Clean webpage-to-Markdown extraction without raw HTML bloat |
| `everyinfra_video_transcript` | Per-platform captions & ASR across 9 video platforms (`$0.56/1K` captions, `$2.50/1K min` long-video ASR) |
| `everyinfra_x_search` | Live X (Twitter) search, user timelines, and profiles from `$0.56/1K` |

## Configuration (`~/.openclaw/openclaw.json`)

```json
{
  "plugins": {
    "entries": {
      "everyinfra-openclaw-plugin": {
        "config": {
          "apiKey": "YOUR_EVERYINFRA_API_KEY"
        }
      }
    }
  },
  "tools": {
    "alsoAllow": [
      "everyinfra_social_data",
      "everyinfra_web_search",
      "everyinfra_web_reader",
      "everyinfra_video_transcript",
      "everyinfra_x_search"
    ]
  }
}
```

Or export `EVERYINFRA_API_KEY` in your environment and omit `apiKey` from `openclaw.json`.

## Pricing & Reliability

- Pay-as-you-go USD from **$0.56 / 1K calls**; **Failed synchronous calls are not charged**; prepaid balance never expires.
- Zero runtime dependencies (Node 18+ native `fetch`).
