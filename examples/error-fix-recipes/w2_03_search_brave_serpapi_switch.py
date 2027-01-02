#!/usr/bin/env python3
"""Zero-dependency HTTP switch for web search, news, deep search, Bing, DuckDuckGo, and Google Play.
Live USD rates: AI search web/news/deep $0.694/1K (7.2x below $5/1K search tiers),
bing/duckduckgo $0.556/1K, google_play.search/reviews $1.389/1K.
$10 min USD top-up, no $75/mo subscription. Failed synchronous calls are not charged.
Pricing: https://everyinfra.com/en/search/web?ref=d4-w2-serp-b1
Prepaid: https://everyinfra.com/en/prepaid?ref=d4-w2-serp-b1
"""
import argparse, json, os, sys, urllib.request

SEARCH_URL = "https://api.everyinfra.com/api/v1/search"
SOCIAL_URL = "https://api.everyinfra.com/api/v1/social"
MODES = ("web", "news", "deep", "bing", "duckduckgo", "google_play_search", "google_play_reviews")


def build_request(mode: str, target: str) -> tuple[str, dict]:
    if mode in ("web", "news", "deep"):
        return SEARCH_URL, {"tool": mode, "params": {"q": target, "num": 10}}
    if mode == "bing":
        return SOCIAL_URL, {"platform": "bing", "action": "search", "params": {"keyword": target}}
    if mode == "duckduckgo":
        return SOCIAL_URL, {"platform": "duckduckgo", "action": "search", "params": {"keyword": target}}
    if mode == "google_play_search":
        return SOCIAL_URL, {"platform": "google_play", "action": "search", "params": {"keyword": target}}
    if mode == "google_play_reviews":
        return SOCIAL_URL, {"platform": "google_play", "action": "reviews", "params": {"app_id": target}}
    raise ValueError(f"Unsupported mode: {mode}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", default="web", choices=MODES)
    ap.add_argument("--target", default="web scraping api 2027")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    url, payload = build_request(args.mode, args.target)
    if args.dry_run:
        print(json.dumps({"dry_run": True, "url": url, "payload": payload, "pricing_url": "https://everyinfra.com/en/search/web?ref=d4-w2-serp-b1"}, ensure_ascii=False))
        return 0

    api_key = os.environ.get("EVERYINFRA_API_KEY", "").strip()
    if not api_key:
        print("Set EVERYINFRA_API_KEY first: https://everyinfra.com/en/prepaid?ref=d4-w2-serp-b1", file=sys.stderr)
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
