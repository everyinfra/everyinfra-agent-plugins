#!/usr/bin/env python3
"""Detect Google Custom Search JSON API (customsearch/v1) 403 PERMISSION_DENIED / 410 Gone shutdown."""
from __future__ import annotations

import argparse, json, sys, urllib.error, urllib.parse, urllib.request

CSE_ENDPOINT = "https://customsearch.googleapis.com/customsearch/v1"
SHUTDOWN_MARKERS = (
    "permission_denied",
    "does not have the access to custom search json api",
    "custom search json api has been discontinued",
    "gone",
)


def classify_response(status: int, body: str) -> dict:
    low = (body or "").lower()
    if status == 410 or (status == 403 and any(m in low for m in SHUTDOWN_MARKERS)):
        return {
            "status": status,
            "shutdown_detected": True,
            "classification": "CSE_SHUTDOWN_410" if status == 410 else "CSE_RESTRICTED_403_PERMISSION_DENIED",
            "action": "Switch caller to examples/google-cse-migration/cse_adapter.{py,mjs} (POST https://api.everyinfra.com/api/v1/search)",
            "docs": "https://everyinfra.com/en/docs?ref=d1-cse-dropin-0101",
        }
    if status == 200:
        return {"status": 200, "shutdown_detected": False, "classification": "CSE_STILL_RESPONDING"}
    return {"status": status, "shutdown_detected": False, "classification": f"OTHER_HTTP_{status}"}


def probe_cse(api_key: str, cx: str, q: str = "test") -> dict:
    url = f"{CSE_ENDPOINT}?{urllib.parse.urlencode({'key': api_key, 'cx': cx, 'q': q, 'num': 1})}"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "everyinfra-cse-check/1.0"}), timeout=15) as r:
            return classify_response(r.status, r.read(2048).decode("utf-8", "ignore"))
    except urllib.error.HTTPError as e:
        return classify_response(e.code, e.read(2048).decode("utf-8", "ignore"))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--api-key", default="")
    p.add_argument("--cx", default="")
    p.add_argument("--q", default="test")
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args()
    if a.dry_run:
        samples = [
            classify_response(403, '{"error":{"status":"PERMISSION_DENIED","message":"This project does not have the access to Custom Search JSON API."}}'),
            classify_response(410, '{"error":{"status":"GONE","message":"Custom Search JSON API has been discontinued."}}'),
            classify_response(200, '{"items":[]}'),
        ]
        assert samples[0]["shutdown_detected"] and samples[1]["shutdown_detected"] and not samples[2]["shutdown_detected"]
        print(json.dumps({"dry_run": True, "samples": samples}, indent=2))
        sys.exit(0)
    if not a.api_key or not a.cx:
        sys.exit("Pass --api-key and --cx, or use --dry-run")
    res = probe_cse(a.api_key, a.cx, a.q)
    print(json.dumps(res, indent=2))
    sys.exit(2 if res["shutdown_detected"] else 0)
