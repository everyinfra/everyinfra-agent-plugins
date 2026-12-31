#!/usr/bin/env python3
"""Drop-in Google Custom Search JSON API (customsearch/v1) -> EveryInfra /api/v1/search adapter."""
from __future__ import annotations

import argparse, json, os, re, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

API_URL = "https://api.everyinfra.com/api/v1/search"


def _date_restrict_to_after(expr: str) -> str | None:
    m = re.fullmatch(r"([dwmy])(\d+)", (expr or "").strip().lower())
    if not m:
        return None
    days = {"d": 1, "w": 7, "m": 30, "y": 365}[m.group(1)] * int(m.group(2))
    return (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%d")


def translate_cse_params(
    q: str, *, site: str = "", num: int = 10, start: int = 1, gl: str = "",
    date_restrict: str = "", search_type: str = "", deep: bool = False,
) -> dict:
    if search_type.lower() == "image":
        return {"tool": "media", "params": {"q": q, "kind": "image", "num": num}}
    if deep:
        return {"tool": "deep", "params": {"q": f"site:{site} {q}".strip() if site else q, "num": num, "full": True}}
    params: dict = {"q": q, "num": num, "page": max(1, ((max(1, start) - 1) // max(1, num)) + 1)}
    if site:
        params["site"] = site
    if gl:
        params["location"] = gl
    if after := _date_restrict_to_after(date_restrict):
        params["after"] = after
    return {"tool": "web", "params": params}


def cse_search(q: str, *, api_key: str = "", dry_run: bool = False, **kwargs) -> dict:
    payload = translate_cse_params(q, **kwargs)
    if dry_run:
        return {"dry_run": True, "request": payload, "items": [{"title": "Dry-run result", "link": "https://example.com", "snippet": "Translated cleanly without network call.", "displayLink": "example.com"}]}
    key = api_key or os.environ.get("EVERYINFRA_API_KEY", "")
    if not key:
        raise ValueError("Set EVERYINFRA_API_KEY (https://everyinfra.com/en/prepaid?ref=d1-cse-dropin-0101)")
    req = urllib.request.Request(API_URL, data=json.dumps(payload).encode(), headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json", "User-Agent": "everyinfra-cse-adapter/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = json.loads(resp.read().decode("utf-8"))
    rows = raw.get("results") or raw.get("data", {}).get("results") or raw.get("items") or []
    items = [{"title": r.get("title", ""), "link": r.get("url") or r.get("link", ""), "snippet": r.get("snippet") or r.get("content", ""), "displayLink": urllib.parse.urlsplit(r.get("url") or r.get("link", "")).netloc} for r in rows]
    return {"searchInformation": {"totalResults": str(len(items))}, "items": items, "raw": raw}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--q", default="customsearch v1 shutdown migration")
    p.add_argument("--site", default="github.com")
    p.add_argument("--num", type=int, default=10)
    p.add_argument("--start", type=int, default=1)
    p.add_argument("--gl", default="us")
    p.add_argument("--date-restrict", default="m1")
    p.add_argument("--search-type", default="")
    p.add_argument("--deep", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args()
    print(json.dumps(cse_search(a.q, site=a.site, num=a.num, start=a.start, gl=a.gl, date_restrict=a.date_restrict, search_type=a.search_type, deep=a.deep, dry_run=a.dry_run), indent=2))
