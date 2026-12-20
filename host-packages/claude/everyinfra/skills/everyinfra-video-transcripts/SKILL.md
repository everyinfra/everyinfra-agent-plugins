---
name: everyinfra-video-transcripts
description: Extract platform-native video captions and transcripts strictly via per-platform endpoints across YouTube, TikTok, Douyin, Bilibili, X/Twitter, Reddit, Facebook, LinkedIn, and Youku. Use for video summarization, content repurposing, or research pipelines.
---

# EveryInfra platform-native video transcripts

Always invoke the exact per-platform transcript action via `everyinfra_call` (native captions and long-video ASR are routed per platform). Do not call a generic `/api/v1/transcript` route.

| Platform | Action |
|---|---|
| `youtube` | `transcript` |
| `tiktok` | `transcript` |
| `douyin` | `transcript` |
| `bilibili` | `subtitles` |
| `twitter` | `video_transcript` |
| `reddit` | `post_transcript` |
| `facebook` | `post_transcript` |
| `linkedin` | `transcript` |
| `youku` | `transcript` |

1. Detect the platform from the video URL and verify its exact parameter schema with `everyinfra_list_capabilities` if needed.
2. Fetch the native transcript first; preserve timestamps and speaker cues when summarizing, quoting, or translating.
3. For unsupported platforms, tell the user directly rather than guessing an action name.
4. When processing multiple videos, cap concurrency, retry `429/502/503/504` with backoff, and attach `Idempotency-Key` on async calls.
