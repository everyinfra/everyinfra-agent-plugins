#!/usr/bin/env python3
"""50-line stdlib read-only PRAW compatibility shim backed by EveryInfra Reddit API."""
import json, os, urllib.request, uuid

API_URL = "https://api.everyinfra.com/api/v1/social"
_TIME = {"hour": "past_hour", "day": "past_day", "week": "past_week", "month": "past_month", "year": "past_year", "all": "all_time"}
_SORT = {"new": "newest", "hot": "popular", "relevance": "relevance", "top": "top", "comments": "popular"}
_RO = "Read-only shim: EveryInfra replaces public Reddit read queries only; posting, voting, and moderation are unsupported."


def _ro(*_a, **_k): raise NotImplementedError(_RO)
def _items(r):
    d = r.get("data", r)
    if isinstance(d, list): return d
    return next((d[k] for k in ("items", "posts", "comments", "results") if isinstance(d, dict) and isinstance(d.get(k), list)), [])


class Comment:
    reply = upvote = downvote = delete = _ro
    def __init__(self, d):
        self.raw, self.id, self.body, self.author = d, d.get("id", ""), d.get("text", ""), d.get("author_username", "")
        self.score, self.url, self.depth, self.parent_id = d.get("like_count", 0), d.get("url", ""), d.get("depth", 0), d.get("parent_id")


class Submission:
    reply = upvote = downvote = delete = _ro
    def __init__(self, reddit, data=None, *, id="", url=""):
        self._r, self.raw = reddit, dict(data or {})
        self.url = url or self.raw.get("url") or (f"https://www.reddit.com/comments/{id}/" if id else "")
        self.id, self.title, self.selftext = id or self.raw.get("id", ""), self.raw.get("title", ""), self.raw.get("text", "")
        self.author, self.score, self.num_comments = self.raw.get("author_username", ""), self.raw.get("like_count", 0), self.raw.get("comment_count", 0)
        self.subreddit, self.created_utc = self.raw.get("community", ""), self.raw.get("posted_at")
    def fetch(self):
        r = self._r._call("post_detail", {"url": self.url})
        self.__init__(self._r, r.get("data") if isinstance(r.get("data"), dict) else r, id=self.id, url=self.url); return self
    @property
    def comments(self): return [Comment(c) for c in _items(self._r._call("comments", {"url": self.url}))]


class Subreddit:
    submit = _ro
    def __init__(self, reddit, name): self._r, self.display_name = reddit, name.removeprefix("r/").strip()
    def _posts(self, sort, limit=10, date_range=None):
        p = {"subreddit": self.display_name, "sort": sort, **({"date_range": date_range} if date_range else {})}
        return [Submission(self._r, x) for x in _items(self._r._call("subreddit_posts", p))[:limit]]
    def hot(self, limit=10): return self._posts("popular", limit)
    def new(self, limit=10): return self._posts("newest", limit)
    def top(self, time_filter="month", limit=10): return self._posts("top", limit, _TIME[time_filter])
    def search(self, query, sort="relevance", time_filter="month", limit=10):
        kw = query if self.display_name.lower() in ("", "all") else f"subreddit:{self.display_name} {query}"
        return [Submission(self._r, x) for x in _items(self._r._call("search", {"keyword": kw, "sort": _SORT.get(sort, sort), "date_range": _TIME[time_filter]}))[:limit]]


class Reddit:
    def __init__(self, api_key="", *, max_cost_usd=0.005, dry_run=False, **_ignored):
        self.api_key, self.max_cost_usd, self.dry_run = api_key or os.environ.get("EVERYINFRA_API_KEY", ""), max_cost_usd, dry_run
    def _call(self, action, params):
        body = {"platform": "reddit", "action": action, "params": params, **({"max_cost_usd": self.max_cost_usd} if self.max_cost_usd is not None else {})}
        if self.dry_run: return {"dry_run": True, "endpoint": API_URL, "request": body, "data": []}
        if not self.api_key: raise ValueError("Set EVERYINFRA_API_KEY (https://everyinfra.com/en/prepaid?ref=d1-praw-dropin-0112)")
        req = urllib.request.Request(API_URL, data=json.dumps(body).encode(), headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json", "Idempotency-Key": str(uuid.uuid4()), "User-Agent": "everyinfra-praw-dropin/1.0"})
        with urllib.request.urlopen(req, timeout=30) as r: return json.loads(r.read().decode())
    def subreddit(self, name): return Subreddit(self, name)
    def submission(self, id="", url=""): return Submission(self, id=id, url=url)
