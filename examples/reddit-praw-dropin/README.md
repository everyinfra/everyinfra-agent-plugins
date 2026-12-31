# 50-Line Read-Only Python `PRAW` Drop-In Shim (Reddit `2027-01-12` API Cutoff)

> **Countdown**: Reddit stops honoring unregistered/unapproved public Data API OAuth apps starting **January 12, 2027** (with remaining legacy access terminating in **March 2027**). Reddit's official migration target (**Devvit**) runs inside Reddit's sandbox and cannot execute external Python cron jobs, market monitors, or AI research pipelines.
>
> [`praw_dropin.py`](./praw_dropin.py) is a **zero-dependency, stdlib Python 3 read-only compatibility shim** that lets you swap `import praw` -> `import praw_dropin as praw` for public subreddit feeds, searches, posts, and comments via EveryInfra's hosted Reddit API (`184` platforms / `1,913` data APIs + `17` AI search tools, pure USD from `$0.56 / 1K`, **failed synchronous calls are not charged**).
>
> [Reddit API Docs](https://everyinfra.com/en/reddit-api?ref=d1-praw-dropin-0112) · [API Docs](https://everyinfra.com/en/docs?ref=d1-praw-dropin-0112) · [USD Pricing](https://everyinfra.com/en/pricing?ref=d1-praw-dropin-0112) · [Instant $10 Key (No Signup)](https://everyinfra.com/en/prepaid?ref=d1-praw-dropin-0112) · [Remote MCP Server](https://everyinfra.com/en/mcp-server?ref=d1-praw-dropin-0112)

---

## 1-Line Import Swap

```python
import os
# Before (breaks when legacy OAuth Data API access is revoked):
# import praw
# After:
import praw_dropin as praw

# Existing client_id / client_secret / user_agent kwargs are accepted and ignored.
reddit = praw.Reddit(api_key=os.environ["EVERYINFRA_API_KEY"], max_cost_usd=0.005)

for post in reddit.subreddit("python").hot(limit=10):
    print(post.id, post.title, post.score, post.url)

for post in reddit.subreddit("LocalLLaMA").new(limit=10):
    print(post.title)

for post in reddit.subreddit("webscraping").top(time_filter="week", limit=10):
    print(post.score, post.title)

for post in reddit.subreddit("python").search("mcp", sort="relevance", time_filter="month", limit=10):
    print(post.title, post.url)

sub = reddit.submission(id="1abc2de").fetch()
for comment in sub.comments:
    print(comment.author, comment.score, comment.body[:120])
```

---

## Method-to-Endpoint Mapping & Live USD Pricing

| PRAW Read Call | EveryInfra `POST /api/v1/social` Action | Verified USD Price | Notes |
|---|---|---|---|
| `subreddit(name).hot(limit=10)` | `reddit` / `subreddit_posts` (`sort="popular"`) | **`$0.556 / 1K`** (`$0.000556/call`) | Up to 10 posts per call |
| `subreddit(name).new(limit=10)` | `reddit` / `subreddit_posts` (`sort="newest"`) | **`$0.556 / 1K`** | Chronological newest posts |
| `subreddit(name).top(time_filter=...)` | `reddit` / `subreddit_posts` (`sort="top"`, `date_range=...`) | **`$0.556 / 1K`** | Maps `hour/day/week/month/year/all` -> `past_*` / `all_time` |
| `subreddit(name).search(query, ...)` | `reddit` / `search` (`keyword="subreddit:<name> <query>"`) | **`$0.792 / 1K`** (`$0.000792/call`) | Maps `new/hot/relevance/top` cleanly |
| `submission(id=...).fetch()` | `reddit` / `post_detail` | **`$0.556 / 1K`** | Accepts full `url` or bare post `id` |
| `submission.comments` | `reddit` / `comments` | **`$0.792 / 1K`** | Returns `Comment` objects (`.id`, `.body`, `.author`, `.score`, `.depth`) |

Need all **26** synchronous Reddit endpoints (including Node.js adapter, `profile`, `user_posts`, `post_transcript`, and `comment_replies`)? See [`examples/reddit-2027-cliff-migration/`](../reddit-2027-cliff-migration/).

---

## Offline Verification (No API Key Required)

```bash
python3 -m unittest discover -s examples/reddit-praw-dropin -p "test_*.py" -v
```

---

## Honest Limitations (Read Before Switching)

- **Read-only public data only**: This shim replaces public read queries (`hot`, `new`, `top`, `search`, `post_detail`, `comments`). It does **not** support write or authenticated account actions — calling `.submit()`, `.reply()`, `.upvote()`, `.downvote()`, or `.delete()` raises `NotImplementedError`. Moderation bots and interactive Reddit apps must still migrate to **Devvit**.
- **Single-page default & keyword-scoped search**: Each `subreddit_posts` / `search` / `comments` call returns one page (~10 items). For multi-page crawling, pass `page_token` directly to `POST /api/v1/social`. `subreddit(name).search(query)` scopes queries with `subreddit:<name> <query>`.
- **Built-in USD spend guard**: Every request sends a top-level `max_cost_usd` cap (default `$0.005`), preventing accidental calls to specialized high-cost endpoints (`user_comments` `$32.40/1K`, `painpoint` `$72.00/1K`), which this shim never invokes. **Failed synchronous calls are not charged.**
