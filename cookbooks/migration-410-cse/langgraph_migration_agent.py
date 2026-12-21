"""LangGraph / LangChain drop-in migration tools for TwitterAPI.io (HTTP 410) & Google CSE (Jan 1, 2027 EOL)."""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
import uuid
from typing import Any, Callable, Dict, List, Optional
from urllib.parse import urlparse

API_BASE = "https://api.everyinfra.com"
RETRYABLE = {429, 502, 503, 504}
RETRY_DELAYS = (1.5, 4.0, 10.0)


def _post_everyinfra(
    path: str,
    payload: Dict[str, Any],
    api_key: Optional[str] = None,
    transport: Optional[Callable[[str, Dict[str, Any], Dict[str, str]], Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    key = api_key or os.environ.get("EVERYINFRA_API_KEY", "")
    if not key:
        raise ValueError("Missing EVERYINFRA_API_KEY. Create one at https://everyinfra.com/app?ref=d1-mig-cook-b1")
    headers = {
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
        "Idempotency-Key": f"lgmig-{uuid.uuid4().hex[:16]}",
        "User-Agent": "everyinfra-langgraph-migration/0.1.0",
    }
    url = f"{API_BASE}{path}"
    if transport is not None:
        return transport(url, payload, headers)
    data = json.dumps(payload).encode("utf-8")
    last_err: Optional[Exception] = None
    for attempt in range(len(RETRY_DELAYS) + 1):
        req = urllib.request.Request(url, data=data, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=60.0) as resp:
                return json.loads(resp.read().decode("utf-8", "replace") or "{}")
        except urllib.error.HTTPError as exc:
            last_err = exc
            if exc.code in RETRYABLE and attempt < len(RETRY_DELAYS):
                time.sleep(RETRY_DELAYS[attempt])
                continue
            raise RuntimeError(f"EveryInfra HTTP {exc.code}: {exc.read().decode('utf-8', 'replace')[:300]}") from exc
    raise RuntimeError(f"EveryInfra request failed: {last_err}")


def x_search_dropin(
    keyword: str,
    api_key: Optional[str] = None,
    transport: Optional[Callable[[str, Dict[str, Any], Dict[str, str]], Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Use when replacing TwitterAPI.io advanced search (HTTP 410) with EveryInfra twitter/search ($0.79/1K)."""
    raw = _post_everyinfra(
        "/api/v1/social",
        {"platform": "twitter", "action": "search", "params": {"keyword": keyword}},
        api_key=api_key,
        transport=transport,
    )
    rows = (raw.get("data") or {}).get("results") or raw.get("results") or []
    tweets: List[Dict[str, Any]] = [
        {
            "id": str(r.get("id") or r.get("tweet_id") or ""),
            "text": r.get("text") or r.get("full_text") or "",
            "url": r.get("url") or (f"https://x.com/i/status/{r.get('id')}" if r.get("id") else ""),
            "likeCount": r.get("like_count", r.get("likes", 0)),
        }
        for r in rows
    ]
    return {"status": "success", "provider": "EveryInfra", "tweets": tweets}


def x_user_posts_dropin(
    username: str,
    api_key: Optional[str] = None,
    transport: Optional[Callable[[str, Dict[str, Any], Dict[str, str]], Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Use when replacing TwitterAPI.io user timeline (HTTP 410) with EveryInfra twitter/user_posts ($0.56/1K)."""
    clean_user = username.lstrip("@").strip()
    raw = _post_everyinfra(
        "/api/v1/social",
        {"platform": "twitter", "action": "user_posts", "params": {"username": clean_user}},
        api_key=api_key,
        transport=transport,
    )
    rows = (raw.get("data") or {}).get("results") or raw.get("results") or []
    return {"status": "success", "username": clean_user, "tweets": rows}


def google_cse_dropin(
    query: str,
    num: int = 10,
    api_key: Optional[str] = None,
    transport: Optional[Callable[[str, Dict[str, Any], Dict[str, str]], Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Use when replacing Google Custom Search JSON API (Jan 1, 2027 EOL) with EveryInfra live web search ($0.69/1K)."""
    raw = _post_everyinfra(
        "/api/v1/search",
        {"tool": "web", "params": {"q": query, "num": max(1, min(20, num))}},
        api_key=api_key,
        transport=transport,
    )
    rows = (raw.get("data") or {}).get("results") or raw.get("results") or []
    items = []
    for r in rows:
        link = r.get("url") or r.get("link") or ""
        items.append(
            {
                "kind": "customsearch#result",
                "title": r.get("title") or "",
                "link": link,
                "displayLink": urlparse(link).netloc if link else "",
                "snippet": r.get("snippet") or r.get("description") or "",
            }
        )
    return {
        "kind": "customsearch#search",
        "searchInformation": {"totalResults": str(len(items))},
        "items": items,
    }


def build_langgraph_tools(api_key: Optional[str] = None):
    """Wrap the 3 drop-in functions as LangChain/LangGraph BaseTools when langchain-core is installed."""
    from langchain_core.tools import StructuredTool

    return [
        StructuredTool.from_function(
            func=lambda keyword: json.dumps(x_search_dropin(keyword, api_key=api_key), ensure_ascii=False),
            name="everyinfra_x_search_dropin",
            description="Use when replacing TwitterAPI.io search (HTTP 410) to fetch live X/Twitter posts ($0.79/1K).",
        ),
        StructuredTool.from_function(
            func=lambda username: json.dumps(x_user_posts_dropin(username, api_key=api_key), ensure_ascii=False),
            name="everyinfra_x_user_posts_dropin",
            description="Use when replacing TwitterAPI.io user timeline (HTTP 410) to fetch an X account's recent posts ($0.56/1K).",
        ),
        StructuredTool.from_function(
            func=lambda query, num=10: json.dumps(google_cse_dropin(query, num=num, api_key=api_key), ensure_ascii=False),
            name="everyinfra_google_cse_dropin",
            description="Use when replacing Google Custom Search JSON API (Jan 1, 2027 EOL) with live web search ($0.69/1K).",
        ),
    ]
