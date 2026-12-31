# Reddit API 2027 Cliff Drop-In Migration Kit (PRAW / OAuth Replacement)

> **TL;DR**: Move read-only Reddit data pipelines off PRAW / Snoowrap / Reddit OAuth before the **`2027-01-12`** Reddit API cliff to EveryInfra **`POST https://api.everyinfra.com/api/v1/social`** (`platform: "reddit"`) in ~60 lines of zero-dependency Python or Node.js — or connect our hosted Remote MCP server (`https://api.everyinfra.com/mcp`) directly from Claude Code, Cursor, Codex, or VS Code.
>
> **Pricing & Scope**: **26 synchronous Reddit endpoints** behind one Bearer API key (part of EveryInfra's `184` platforms / `1,913` Data & SEO/GEO APIs + `17` AI search tools) — **24 standard endpoints at `$0.56–$0.79 / 1K`**, plus transparent pricing on 2 specialized endpoints (`user_comments` `$32.40 / 1K`, `painpoint` `$72.00 / 1K`). Pay-as-you-go USD, zero monthly subscription, per-call `max_cost_usd` guard, and **failed synchronous calls are not charged**.
>
> [Reddit API Reference](https://everyinfra.com/en/reddit-api?ref=d1-rdt-mig) · [API Docs](https://everyinfra.com/en/docs?ref=d1-rdt-mig) · [Transparent USD Pricing](https://everyinfra.com/en/pricing?ref=d1-rdt-mig) · [Remote MCP Setup](https://everyinfra.com/en/mcp-server?ref=d1-rdt-mig) ([`.md`](https://everyinfra.com/en/mcp-server.md)) · [Instant $10 Prepaid Key (No Signup)](https://everyinfra.com/en/prepaid?ref=d1-rdt-mig) · [Console](https://everyinfra.com/app?ref=d1-rdt-mig)

---

## 1. PRAW / OAuth to EveryInfra Mapping (`26` Sync Endpoints)

All 26 Reddit capabilities run synchronously via `POST https://api.everyinfra.com/api/v1/social` with `{"platform": "reddit", "action": "<action>", "params": {...}}`:

| PRAW / Reddit OAuth Call | EveryInfra `action` | Required `params` | Live USD / 1K |
|---|---|---|---|
| `reddit.subreddit("python").hot()` / `.new()` | `subreddit_posts` | `subreddit` | **`$0.556 / 1K`** |
| `reddit.submission(url=...)` | `post_detail` | `url` | **`$0.556 / 1K`** |
| Batch submission lookup (`info(fullnames=...)`) | `posts_batch` | `urls` | **`$0.556 / 1K`** |
| `reddit.redditor("spez").submissions.new()` | `user_posts` | `username` | **`$0.556 / 1K`** |
| User search | `search_users` | `keyword` | **`$0.556 / 1K`** |
| Trending posts feed | `trending_posts` | *(none)* | **`$0.556 / 1K`** |
| `reddit.subreddit("all").search("...")` | `search` | `keyword` | **`$0.792 / 1K`** |
| `submission.comments.list()` | `comments` | `url` | **`$0.792 / 1K`** |
| Nested reply expansion | `comment_replies` / `comments_lookup` | `url` / `comment_urls` | **`$0.792 / 1K`** |
| `reddit.redditor("spez")` profile metadata | `profile` | `username` | **`$0.792 / 1K`** |
| `reddit.subreddit("python")` info / rules / highlights | `subreddit_info` / `subreddit_rules` / `subreddit_highlights` | `subreddit` | **`$0.792 / 1K`** |
| Reddit video post transcript (vertical endpoint) | `post_transcript` | `url` | **`$0.792 / 1K`** |
| Discovery feeds (`explore`, `popular_posts`, `news_posts`, `games_posts`, `trending_searches`, `search_suggest`, `topic_subreddits`, `user_subreddits`, `user_trophies`) | *(exact action name)* | *(see catalog)* | **`$0.792 / 1K`** |
| `reddit.redditor("spez").comments.new()` *(high-cost specialized)* | `user_comments` | `username` | **`$32.40 / 1K`** (`$32.403`) |
| Multi-thread buyer pain-point synthesis *(high-cost specialized)* | `painpoint` | `keyword` | **`$72.00 / 1K`** (`$72.000`) |

> Live catalog verification (no key required): `GET https://api.everyinfra.com/api/v1/social/catalog?platform=reddit`

### Honest Trade-Offs & Boundaries (Read Before Cutting Over)

1. **Read-only public data (no write/mod OAuth)**: EveryInfra covers public Reddit reads (`posts`, `comments`, `subreddits`, `profiles`, `search`, `post_transcript`). It does **not** submit posts, reply, upvote, send DMs, read private subreddits, or run moderation actions — keep official Reddit OAuth for write/bot workflows.
2. **Transparent high-cost specialized endpoints**: While 24 of 26 sync endpoints cost `$0.556–$0.792 / 1K`, `user_comments` costs **`$32.40 / 1K`** (and on some requests comment bodies are truncated to the first 300 characters) and `painpoint` costs **`$72.00 / 1K`**. Pass top-level `max_cost_usd` (e.g. `0.005`) or keep `allow_high_cost=False` in the adapters below so bulk loops never accidentally invoke specialized endpoints.
3. **Optional field variance vs PRAW objects**: On some responses, `search`/`subreddit_posts`/`post_detail` omit optional fields (`flair`, `thumbnail_url`, `image_urls`), and `comments` may omit `parent_id`, `depth`, or `is_op`. Treat those fields as optional when normalizing downstream.

---

## 2. Ready-to-Run PRAW/OAuth Adapters (Zero Dependencies)

### A. Python (`praw_adapter.py`)

```bash
# Offline dry-run (no API key required — prints translated payload & cost guard)
python3 examples/reddit-2027-cliff-migration/praw_adapter.py --dry-run

# Offline unit tests (blocks outbound sockets)
python3 examples/reddit-2027-cliff-migration/test_reddit_adapter.py -v

# Live run
export EVERYINFRA_API_KEY="ei_..."
python3 examples/reddit-2027-cliff-migration/praw_adapter.py --action search --keyword "google custom search shutdown"
```

### B. Node.js (`reddit_adapter.mjs`)

```bash
# Offline dry-run (Node 18+ stdlib fetch, zero npm dependencies)
node examples/reddit-2027-cliff-migration/reddit_adapter.mjs --dry-run

# Live run
export EVERYINFRA_API_KEY="ei_..."
node examples/reddit-2027-cliff-migration/reddit_adapter.mjs --action subreddit_posts --subreddit LocalLLaMA
```

---

## 3. Remote MCP Server Option (Zero Wrapper Code for AI Agents)

Connect EveryInfra's hosted Remote MCP server (`https://api.everyinfra.com/mcp`, `10` unified tools covering all `184` platforms / `1,913` APIs + `17` AI search tools):

```bash
claude mcp add --transport http everyinfra https://api.everyinfra.com/mcp \
  --header "Authorization: Bearer $EVERYINFRA_API_KEY"
```

- Full Reddit endpoint schemas: [everyinfra.com/en/reddit-api](https://everyinfra.com/en/reddit-api?ref=d1-rdt-mig)
- Remote MCP setup: [everyinfra.com/en/mcp-server](https://everyinfra.com/en/mcp-server?ref=d1-rdt-mig) (Markdown mirror: [everyinfra.com/en/mcp-server.md](https://everyinfra.com/en/mcp-server.md))
- Migrating off Google Custom Search JSON API too? See [`examples/google-cse-migration/`](../google-cse-migration/).
