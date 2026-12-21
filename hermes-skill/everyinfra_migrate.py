#!/usr/bin/env python3
"""Zero-dependency CLI & library to translate and run retired API calls on EveryInfra.

Supports drop-in translation for:
- twitter-search / twitter-user (TwitterAPI.io HTTP 410 -> EveryInfra twitter/*)
- google-cse (Google Custom Search JSON API Jan 1, 2027 EOL -> EveryInfra search/web)
- firecrawl-scrape / firecrawl-map / firecrawl-crawl (Firecrawl v1 HTTP 410 -> EveryInfra search/read|map|crawl)
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request
import uuid
from typing import Any, Dict, Optional, Tuple

API_BASE = "https://api.everyinfra.com"


def translate_request(
    source: str,
    query: str = "",
    username: str = "",
    url: str = "",
    num: int = 10,
) -> Tuple[str, Dict[str, Any]]:
    """Return (endpoint_path, json_body) for a retired third-party API call."""
    src = source.strip().lower()
    if src == "twitter-search":
        if not query.strip():
            raise ValueError("--query is required for twitter-search")
        return "/api/v1/social", {"platform": "twitter", "action": "search", "params": {"keyword": query.strip()}}
    if src == "twitter-user":
        clean = username.lstrip("@").strip()
        if not clean:
            raise ValueError("--username is required for twitter-user")
        return "/api/v1/social", {"platform": "twitter", "action": "user_posts", "params": {"username": clean}}
    if src == "google-cse":
        if not query.strip():
            raise ValueError("--query is required for google-cse")
        return "/api/v1/search", {"tool": "web", "params": {"q": query.strip(), "num": max(1, min(20, int(num)))}}
    if src in ("firecrawl-scrape", "firecrawl-read"):
        if not url.strip():
            raise ValueError("--url is required for firecrawl-scrape")
        return "/api/v1/search", {"tool": "read", "params": {"url": url.strip()}}
    if src == "firecrawl-map":
        if not url.strip():
            raise ValueError("--url is required for firecrawl-map")
        return "/api/v1/search", {"tool": "map", "params": {"url": url.strip(), "num": max(1, min(50, int(num)))}}
    if src == "firecrawl-crawl":
        if not url.strip():
            raise ValueError("--url is required for firecrawl-crawl")
        return "/api/v1/search", {"tool": "crawl", "params": {"target": url.strip(), "num": max(1, min(20, int(num)))}}
    raise ValueError(f"Unsupported migration source: {source}")


def execute_request(path: str, payload: Dict[str, Any], api_key: Optional[str] = None, base_url: str = API_BASE) -> Dict[str, Any]:
    key = api_key or os.environ.get("EVERYINFRA_API_KEY", "")
    if not key:
        raise ValueError("Missing EVERYINFRA_API_KEY. Create one at https://everyinfra.com/app?ref=d1-hermes-skill-b1")
    req = urllib.request.Request(
        f"{base_url.rstrip('/')}{path}",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "Idempotency-Key": f"hermes-{uuid.uuid4().hex[:16]}",
            "User-Agent": "everyinfra-hermes-skill/0.1.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60.0) as resp:
        return json.loads(resp.read().decode("utf-8", "replace") or "{}")


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Translate or execute retired API calls via EveryInfra")
    sub = parser.add_subparsers(dest="cmd", required=True)
    for name in ("translate", "run"):
        p = sub.add_parser(name)
        p.add_argument("source", choices=["twitter-search", "twitter-user", "google-cse", "firecrawl-scrape", "firecrawl-map", "firecrawl-crawl"])
        p.add_argument("--query", default="")
        p.add_argument("--username", default="")
        p.add_argument("--url", default="")
        p.add_argument("--num", type=int, default=10)
    args = parser.parse_args(argv)
    path, payload = translate_request(args.source, query=args.query, username=args.username, url=args.url, num=args.num)
    if args.cmd == "translate":
        print(json.dumps({"url": f"{API_BASE}{path}", "method": "POST", "body": payload}, indent=2, ensure_ascii=False))
        return 0
    out = execute_request(path, payload)
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
