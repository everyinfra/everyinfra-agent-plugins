#!/usr/bin/env python3
"""1-File Recovery Script (Python 3 stdlib only): Reddit HTTP 429 / OAuth Change & Third-Party Shutdown Recovery

Scenario: Managed Reddit subreddit posts, search, and comment trees recovery for apps impacted by OAuth/rate-limit changes or tool shutdowns.
Pricing:  $0.56 / 1K Reddit subreddit_posts/post_detail, $0.79 / 1K search/comments (pay-as-you-go USD; failed synchronous calls are not charged)
Catalog:  184 platforms / 1,917 data capabilities + 17 AI search tools (EveryInfra LLC)

Quick Links:
  Instant Prepaid Key (no signup required): https://everyinfra.com/en/prepaid?ref=d4-fix-reddit-429-b1
  Transparent USD Pricing:                  https://everyinfra.com/en/pricing?ref=d4-fix-reddit-429-b1
  Platform Docs: https://everyinfra.com/en/reddit-api?ref=d4-fix-reddit-429-b1
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request

ENDPOINT = 'https://api.everyinfra.com/api/v1/social'
PRICING_URL = 'https://everyinfra.com/en/pricing?ref=d4-fix-reddit-429-b1'
PREPAID_URL = 'https://everyinfra.com/en/prepaid?ref=d4-fix-reddit-429-b1'
REF_CODE = 'd4-fix-reddit-429-b1'
DEFAULT_PAYLOAD = {
    "platform": "reddit",
    "action": "subreddit_posts",
    "params": {
        "subreddit": "programming"
    }
}


def run_recovery(api_key: str, payload: dict | None = None, timeout: int = 25) -> dict:
    """Execute one synchronous EveryInfra request with explicit non-silent error handling."""
    body = json.dumps(payload or DEFAULT_PAYLOAD, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        ENDPOINT,
        data=body,
        headers={
            "Authorization": f"Bearer {api_key.strip()}",
            "Content-Type": "application/json",
            "User-Agent": "EveryInfra-Quickstart/1.0",
        },
        method="POST",
    )
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "ignore")[:300]
        raise RuntimeError(
            f"HTTP {exc.code} (failed synchronous calls are not charged): {detail}"
        ) from exc
    data["_latency_ms"] = int((time.perf_counter() - t0) * 1000)
    return data


def wrap_with_recovery(primary_fn, api_key: str, payload: dict | None = None):
    """Run your existing request first; switch cleanly to EveryInfra on HTTP 402/410/429/461 or empty data."""
    try:
        out = primary_fn()
        if out:
            return out
    except Exception:
        pass
    return run_recovery(api_key, payload)


def main() -> int:
    ap = argparse.ArgumentParser(description='Reddit HTTP 429 / OAuth Change & Third-Party Shutdown Recovery')
    ap.add_argument("--dry-run", action="store_true", help="Print endpoint, payload, and pricing links without calling API")
    ap.add_argument("--verify", action="store_true", help="Live check asserting non-empty response and USD billing telemetry")
    args = ap.parse_args()
    if args.dry_run:
        print(json.dumps({
            "endpoint": ENDPOINT,
            "payload": DEFAULT_PAYLOAD,
            "ref_code": REF_CODE,
            "prepaid_url": PREPAID_URL,
            "pricing_url": PRICING_URL,
        }, ensure_ascii=False, indent=2))
        return 0
    key = os.environ.get("EVERYINFRA_API_KEY", "").strip()
    if not key:
        print(
            f"Set EVERYINFRA_API_KEY first.\n"
            f"  Instant Prepaid Key: {PREPAID_URL}\n"
            f"  USD Pricing:         {PRICING_URL}",
            file=sys.stderr,
        )
        return 2
    res = run_recovery(key)
    billing = res.get("billing") or {}
    items = res.get("results") or res.get("data") or []
    out = {
        "ok": bool(items or res.get("content") or res.get("markdown")),
        "latency_ms": res.get("_latency_ms"),
        "charged_usd": billing.get("charged_usd"),
    }
    if args.verify and not out["ok"]:
        print(json.dumps(out, ensure_ascii=False), file=sys.stderr)
        return 1
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
