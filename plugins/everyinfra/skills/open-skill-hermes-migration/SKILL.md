---
name: open-skill-hermes-migration
description: Open SKILL.md playbook for Hermes, Claude Code, Cursor, and Codex to query 138 structured public data platforms (1,142 APIs), 17 live web search tools, and 9 per-platform video transcript endpoints through EveryInfra, including zero-downtime drop-in migrations off TwitterAPI.io (HTTP 410), Google Custom Search JSON API (Jan 1, 2027 EOL), and Firecrawl v1 (HTTP 410). Use when migrating retired scraping or search APIs or connecting any coding agent to live social, e-commerce, and web data.
---

# Open Skill: EveryInfra 138-Platform Data & Retired API Migration (Hermes · Claude Code · Cursor · Codex)

Use a single EveryInfra Bearer API key against `https://api.everyinfra.com` — via Remote MCP (`https://api.everyinfra.com/mcp`), Cloud CLI (`npx @everyinfra/cli` or `uvx --from everyinfra-cli everyinfra`), or direct REST — without local browsers or cookies.

## 1. Zero-Downtime Migration Matrix

| Retired / Sunsetting Endpoint | EveryInfra Drop-In Endpoint | Exact JSON Request Body |
|---|---|---|
| TwitterAPI.io Advanced Search (`HTTP 410`) | `POST /api/v1/social` | `{"platform": "twitter", "action": "search", "params": {"keyword": "your query"}}` |
| TwitterAPI.io User Timeline (`HTTP 410`) | `POST /api/v1/social` | `{"platform": "twitter", "action": "user_posts", "params": {"username": "handle"}}` |
| TwitterAPI.io Profile / Comments / Video Transcript | `POST /api/v1/social` | `twitter/profile` (`username`), `twitter/comments` (`id`), `twitter/video_transcript` (`url`) — 31 endpoints |
| Google Custom Search JSON API (`customsearch/v1`, Jan 1, 2027 EOL) | `POST /api/v1/search` | `{"tool": "web", "params": {"q": "your query", "num": 10}}` (17 tools: `web`, `news`, `forum`, `scholar`, `shopping`, `semantic`, `deep`, `crosscheck`) |
| Firecrawl v1 `/v1/scrape`, `/v1/map`, `/v1/crawl` (`HTTP 410`) | `POST /api/v1/search` | `{"tool": "read", "params": {"url": "https://example.com"}}` (`map` uses `url`, `crawl` uses `url`/`target`) |

## 2. Live Catalog Discovery & Video Transcripts (9 Platforms)

- Always query `GET https://api.everyinfra.com/api/v1/social/catalog` (no auth required) before guessing an action ID or parameter name across the 138 platforms (1,142 endpoints).
- Video transcripts are strictly per-platform vertical endpoints: `youtube/transcript`, `tiktok/transcript`, `douyin/transcript`, `bilibili/subtitles`, `twitter/video_transcript`, `reddit/post_transcript`, `facebook/post_transcript`, `linkedin/transcript`, `youku/transcript`.
- Include an `Idempotency-Key` header on `POST` calls, apply exponential backoff on `429/502/503/504`, and poll `GET /api/v1/jobs/{job_id}` whenever a response returns an async `job_id`.

## 3. Multi-Host Install (Hermes, Claude Code, Cursor, Codex)

- **Via `skills.sh`**: `npx -y skills add everyinfra/everyinfra-agent-plugins`
- **Via Hermes / Claude Code / Cursor / Codex**: copy this `SKILL.md` into `~/.hermes/skills/everyinfra/`, `~/.claude/skills/everyinfra/`, `.cursor/rules/`, or `~/.codex/skills/everyinfra/`.
- **Console & API Docs**: [everyinfra.com/en/docs](https://everyinfra.com/en/docs?ref=d1-hermes-skill-b1) · [everyinfra.com/app](https://everyinfra.com/app?ref=d1-hermes-skill-b1)
