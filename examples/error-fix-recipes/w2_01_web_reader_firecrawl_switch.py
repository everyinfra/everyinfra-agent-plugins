#!/usr/bin/env python3
"""Zero-dependency HTTP switch for web reading, Markdown extraction, and site crawling.
Avoids silent cloud URL forwarding, local browser session leaks, and headless UA mismatch.
Live USD rates: web_reader.read_url $0.556/1K, screenshot $0.722/1K, crawl_site $1.958/1K,
AI search read/crawl $0.694/1K. $10 min USD top-up. Failed synchronous calls are not charged.
Pricing: https://everyinfra.com/en/search/read?ref=d4-w2-webread-b1
Docs: https://everyinfra.com/en/web-reader-api?ref=d4-w2-webread-b1
"""
import argparse, json, os, sys, urllib.request

SEARCH_URL = "https://api.everyinfra.com/api/v1/search"
SOCIAL_URL = "https://api.everyinfra.com/api/v1/social"
MODES = ("read_url", "crawl_site", "screenshot", "search_read", "search_crawl")


def build_request(mode: str, target: str) -> tuple[str, dict]:
    if mode == "read_url":
        return SOCIAL_URL, {"platform": "web_reader", "action": "read_url", "params": {"url": target}}
    if mode == "crawl_site":
        return SOCIAL_URL, {"platform": "web_reader", "action": "crawl_site", "params": {"url": target, "max_pages": 5}}
    if mode == "screenshot":
        return SOCIAL_URL, {"platform": "web_reader", "action": "screenshot", "params": {"url": target}}
    if mode == "search_read":
        return SEARCH_URL, {"tool": "read", "params": {"url": target}}
    if mode == "search_crawl":
        return SEARCH_URL, {"tool": "crawl", "params": {"url": target, "num": 5}}
    raise ValueError(f"Unsupported mode: {mode}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", default="read_url", choices=MODES)
    ap.add_argument("--target", default="https://example.com")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    url, payload = build_request(args.mode, args.target)
    if args.dry_run:
        print(json.dumps({"dry_run": True, "url": url, "payload": payload, "pricing_url": "https://everyinfra.com/en/search/read?ref=d4-w2-webread-b1"}, ensure_ascii=False))
        return 0

    api_key = os.environ.get("EVERYINFRA_API_KEY", "").strip()
    if not api_key:
        print("Set EVERYINFRA_API_KEY first: https://everyinfra.com/en/prepaid?ref=d4-w2-webread-b1", file=sys.stderr)
        return 2

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=45) as resp:
        print(resp.read().decode("utf-8")[:2400])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
