#!/usr/bin/env python3
"""Drop-in read-only Reddit PRAW/OAuth -> EveryInfra /api/v1/social adapter (stdlib Python 3)."""
from __future__ import annotations

import argparse, json, os, urllib.request, uuid

API_URL = "https://api.everyinfra.com/api/v1/social"
HIGH_COST_ACTIONS = {"user_comments": 32.403, "painpoint": 72.000}


class EveryInfraReddit:
    def __init__(self, api_key: str = "", *, max_cost_usd: float | None = 0.005, allow_high_cost: bool = False):
        self.api_key = api_key or os.environ.get("EVERYINFRA_API_KEY", "")
        self.max_cost_usd = max_cost_usd
        self.allow_high_cost = allow_high_cost

    def build_request(self, action: str, params: dict) -> dict:
        if action in HIGH_COST_ACTIONS and not self.allow_high_cost:
            raise ValueError(f"Blocked high-cost action '{action}' (${HIGH_COST_ACTIONS[action]:.2f}/1K). Pass allow_high_cost=True to opt in.")
        body: dict = {"platform": "reddit", "action": action, "params": params}
        if self.max_cost_usd is not None:
            body["max_cost_usd"] = self.max_cost_usd
        return body

    def call(self, action: str, params: dict, *, dry_run: bool = False) -> dict:
        body = self.build_request(action, params)
        if dry_run:
            return {"dry_run": True, "endpoint": API_URL, "request": body}
        if not self.api_key:
            raise ValueError("Set EVERYINFRA_API_KEY (https://everyinfra.com/en/prepaid?ref=d1-rdt-mig)")
        req = urllib.request.Request(
            API_URL,
            data=json.dumps(body).encode("utf-8"),
            headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json", "Idempotency-Key": str(uuid.uuid4()), "User-Agent": "everyinfra-reddit-adapter/1.0"},
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def subreddit_posts(self, subreddit: str, *, dry_run: bool = False) -> dict:
        return self.call("subreddit_posts", {"subreddit": subreddit}, dry_run=dry_run)

    def search(self, keyword: str, *, dry_run: bool = False) -> dict:
        return self.call("search", {"keyword": keyword}, dry_run=dry_run)

    def post_detail(self, url: str, *, dry_run: bool = False) -> dict:
        return self.call("post_detail", {"url": url}, dry_run=dry_run)

    def comments(self, url: str, *, dry_run: bool = False) -> dict:
        return self.call("comments", {"url": url}, dry_run=dry_run)

    def profile(self, username: str, *, dry_run: bool = False) -> dict:
        return self.call("profile", {"username": username}, dry_run=dry_run)

    def user_posts(self, username: str, *, dry_run: bool = False) -> dict:
        return self.call("user_posts", {"username": username}, dry_run=dry_run)

    def post_transcript(self, url: str, *, dry_run: bool = False) -> dict:
        return self.call("post_transcript", {"url": url}, dry_run=dry_run)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--action", default="subreddit_posts")
    p.add_argument("--subreddit", default="LocalLLaMA")
    p.add_argument("--keyword", default="")
    p.add_argument("--url", default="")
    p.add_argument("--username", default="")
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args()
    params = {k: v for k, v in [("subreddit", a.subreddit if a.action.startswith("subreddit") else ""), ("keyword", a.keyword), ("url", a.url), ("username", a.username)] if v}
    print(json.dumps(EveryInfraReddit().call(a.action, params, dry_run=a.dry_run), indent=2))
