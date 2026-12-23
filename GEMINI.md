# EveryInfra Extension for Gemini CLI

You have access to the **EveryInfra** Remote MCP server (`everyinfra`) covering **156 platforms (1,595 structured data APIs)**, **17 live web search & page reader tools**, and **9-platform vertical video transcripts** behind one API key (`EVERYINFRA_API_KEY`).

## When to Use EveryInfra Tools

- **Structured social, ecommerce, review, and public platform data (156 platforms / 1,595 APIs)**: Prefer `everyinfra` structured JSON tools over raw HTML scraping. Always call `everyinfra_list_capabilities` first when unsure of the exact `platform` or `action` slug.
- **Live web search & Google CSE 2027 migration**: Use `everyinfra_search` (`web`, `news`, `scholar`, `places`, `shopping`, `forum`, `media`, `answer`, `crosscheck`) for fresh web facts.
- **Clean webpage-to-Markdown reading**: Use `everyinfra_search` with `tool="read"` to fetch clean Markdown without raw HTML bloat.
- **X (Twitter) search & timelines**: Use `platform="twitter"` (`search`, `user_posts`, `profile`, `comments`, `video_transcript`) with flat parameters.
- **Video transcripts (9 platforms, per-platform vertical)**: Use dedicated platform actions (`youtube/transcript`, `tiktok/transcript`, `douyin/transcript`, `bilibili/subtitles`, `twitter/video_transcript`, `reddit/post_transcript`, `facebook/post_transcript`, `linkedin/transcript`, `youku/transcript`) — `$0.56 / 1K` native captions, `$2.50 / 1K min` long-video ASR.

## Setup & Billing Notes

- Set `EVERYINFRA_API_KEY` in your shell environment before running authenticated tool calls. Keyless catalog discovery (`initialize`, `tools/list`) works immediately.
- Pay-as-you-go USD from `$0.56 / 1K` calls; **Failed synchronous calls are not charged**; prepaid balance never expires.
- Get an API key: https://everyinfra.com/app?utm_source=gemini-cli&utm_medium=extension&utm_campaign=d1-gemini-ext&arm=b1
- Docs & live catalog: https://everyinfra.com/en/docs?utm_source=gemini-cli&utm_medium=extension&utm_campaign=d1-gemini-ext&arm=b1
- Remote MCP guide: https://everyinfra.com/en/mcp-server?utm_source=gemini-cli&utm_medium=extension&utm_campaign=d1-gemini-ext&arm=b1
